"""RFC 6962 style SHA-256 Merkle tree with inclusion and consistency proofs."""

from __future__ import annotations

from typing import Sequence

from core.models import EMPTY_ROOT, hash_node


def _largest_power_of_two_less_than(n: int) -> int:
    """Return the largest power of 2 strictly less than n (n >= 2)."""
    return 1 << ((n - 1).bit_length() - 1)


def compute_root(leaf_hashes: Sequence[str]) -> str:
    """Compute the Merkle root for a sequence of 64-char hex leaf hashes."""
    if not leaf_hashes:
        return EMPTY_ROOT
    level = list(leaf_hashes)
    while len(level) > 1:
        next_level: list[str] = []
        for i in range(0, len(level), 2):
            if i + 1 < len(level):
                next_level.append(hash_node(level[i], level[i + 1]))
            else:
                next_level.append(level[i])
        level = next_level
    return level[0]


def inclusion_proof(
    leaf_hashes: Sequence[str],
    index: int,
    tree_size: int | None = None,
) -> list[dict[str, str]]:
    """Generate an inclusion proof for leaf at `index` in a tree of `tree_size`.

    Each proof step is `{"side": "left" | "right", "hash": "<64-char hex>"}`.
    """
    n = len(leaf_hashes) if tree_size is None else tree_size
    if n <= 0 or n > len(leaf_hashes):
        raise ValueError(f"Invalid tree_size: {n}")
    if index < 0 or index >= n:
        raise ValueError(f"Leaf index {index} out of range for tree_size {n}")

    level = list(leaf_hashes[:n])
    idx = index
    proof: list[dict[str, str]] = []

    while len(level) > 1:
        next_level: list[str] = []
        for i in range(0, len(level), 2):
            if i + 1 < len(level):
                if i == idx:
                    proof.append({"side": "right", "hash": level[i + 1]})
                elif i + 1 == idx:
                    proof.append({"side": "left", "hash": level[i]})
                next_level.append(hash_node(level[i], level[i + 1]))
            else:
                next_level.append(level[i])
        idx //= 2
        level = next_level

    return proof


def verify_inclusion(
    leaf_hash: str,
    index: int,
    tree_size: int,
    proof: Sequence[dict[str, str]],
    root_hash: str,
) -> bool:
    """Verify an inclusion proof against `root_hash`."""
    if tree_size <= 0 or index < 0 or index >= tree_size:
        return False

    current = leaf_hash
    idx = index
    level_size = tree_size
    proof_idx = 0

    try:
        while level_size > 1:
            is_odd_last = (level_size % 2 == 1) and (idx == level_size - 1)
            if not is_odd_last:
                if proof_idx >= len(proof):
                    return False
                step = proof[proof_idx]
                proof_idx += 1
                side = step["side"]
                sibling = step["hash"]
                expected_side = "right" if (idx % 2 == 0) else "left"
                if side != expected_side:
                    return False
                if side == "right":
                    current = hash_node(current, sibling)
                else:
                    current = hash_node(sibling, current)
            idx //= 2
            level_size = (level_size + 1) // 2
    except (KeyError, TypeError, ValueError):
        return False

    return proof_idx == len(proof) and current == root_hash


def _subproof(
    m: int,
    leaves: Sequence[str],
    complete_subtree: bool,
) -> list[str]:
    """RFC 6962 Section 2.1.2 SUBPROOF helper."""
    n = len(leaves)
    if m == n:
        return [] if complete_subtree else [compute_root(leaves)]
    k = _largest_power_of_two_less_than(n)
    if m <= k:
        return _subproof(m, leaves[:k], complete_subtree) + [compute_root(leaves[k:])]
    return _subproof(m - k, leaves[k:], False) + [compute_root(leaves[:k])]


def consistency_proof(
    leaf_hashes: Sequence[str],
    from_size: int,
    to_size: int,
) -> list[str]:
    """Generate an RFC 6962 consistency proof between `from_size` and `to_size`."""
    if from_size < 0 or to_size < 0 or from_size > to_size or to_size > len(leaf_hashes):
        raise ValueError(
            f"Invalid consistency range: from_size={from_size}, to_size={to_size}, len={len(leaf_hashes)}"
        )
    if from_size == 0 or from_size == to_size:
        return []
    return _subproof(from_size, leaf_hashes[:to_size], True)


def verify_consistency(
    from_size: int,
    to_size: int,
    from_root: str,
    to_root: str,
    proof: Sequence[str],
) -> bool:
    """Verify an RFC 6962 consistency proof between two tree sizes and roots."""
    if from_size < 0 or to_size < 0 or from_size > to_size:
        return False
    if from_size == 0:
        return from_root == EMPTY_ROOT and len(proof) == 0
    if from_size == to_size:
        return from_root == to_root and len(proof) == 0
    if not proof:
        return False

    fn = from_size - 1
    sn = to_size - 1
    while fn & 1:
        fn >>= 1
        sn >>= 1

    if fn == 0:
        fr = from_root
        sr = from_root
        idx = 0
    else:
        fr = proof[0]
        sr = proof[0]
        idx = 1

    try:
        for p in proof[idx:]:
            if sn == 0:
                return False
            if (fn & 1) or (fn == sn):
                fr = hash_node(p, fr)
                sr = hash_node(p, sr)
                while fn != 0 and (fn & 1) == 0:
                    fn >>= 1
                    sn >>= 1
            else:
                sr = hash_node(sr, p)
            fn >>= 1
            sn >>= 1
    except (TypeError, ValueError):
        return False

    return sn == 0 and fr == from_root and sr == to_root


class MerkleTree:
    """Append-only SHA-256 Merkle tree (RFC 6962 style)."""

    def __init__(self, leaf_hashes: Sequence[str] = ()) -> None:
        self._leaves: list[str] = list(leaf_hashes)

    @property
    def size(self) -> int:
        return len(self._leaves)

    @property
    def leaves(self) -> list[str]:
        return list(self._leaves)

    @property
    def root(self) -> str:
        return compute_root(self._leaves)

    def append(self, leaf_hash: str) -> int:
        """Append a 64-char hex leaf hash and return its 0-based index."""
        idx = len(self._leaves)
        self._leaves.append(leaf_hash)
        return idx

    def root_at(self, tree_size: int) -> str:
        """Return the Merkle root for the prefix of `tree_size` leaves."""
        if tree_size < 0 or tree_size > len(self._leaves):
            raise ValueError(f"Invalid tree_size: {tree_size}")
        return compute_root(self._leaves[:tree_size])

    def inclusion_proof(
        self,
        index: int,
        tree_size: int | None = None,
    ) -> list[dict[str, str]]:
        """Generate an inclusion proof for `index` at `tree_size` (defaults to current size)."""
        return inclusion_proof(self._leaves, index, tree_size)

    def consistency_proof(self, from_size: int, to_size: int | None = None) -> list[str]:
        """Generate an RFC 6962 consistency proof from `from_size` to `to_size`."""
        target = self.size if to_size is None else to_size
        return consistency_proof(self._leaves, from_size, target)
