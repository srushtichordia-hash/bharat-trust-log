"""1,00,000-record Merkle tree & verification benchmark harness."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any

# Ensure repo root is importable when invoked as `python bench/benchmark.py`
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from core.merkle import MerkleTree, verify_inclusion
from core.models import compute_leaf_hash, compute_record_hash
from core.signing import generate_keypair, sign_checkpoint, verify_checkpoint


def _build_synthetic_leaves(n_records: int) -> list[str]:
    """Create n_records synthetic leaf hashes using core.models."""
    leaves: list[str] = []
    for i in range(n_records):
        rec_hash = compute_record_hash(
            salt=f"bench-salt-{i}",
            payload={
                "plot": f"Plot {i}",
                "owner": f"Citizen {i}",
                "area_sqm": 100 + (i % 500),
            },
        )
        leaf = {
            "seq": i,
            "record_id": f"LAND-BENCH-{i:06d}",
            "department": "land_records",
            "version": 1,
            "status": "active",
            "prev_record_hash": None,
            "issued_at": "2027-01-15T10:30:00Z",
            "record_hash": rec_hash,
        }
        leaves.append(compute_leaf_hash(leaf))
    return leaves


def run_benchmark(n_records: int = 100_000) -> dict[str, Any]:
    """Benchmark record hashing, Merkle tree build, proof generation, and verification."""
    if n_records <= 0:
        raise ValueError("n_records must be positive")

    t0 = time.perf_counter()
    leaf_hashes = _build_synthetic_leaves(n_records)
    t1 = time.perf_counter()
    record_hash_seconds = t1 - t0

    t2 = time.perf_counter()
    tree = MerkleTree(leaf_hashes)
    root_hash = tree.root
    t3 = time.perf_counter()
    tree_build_seconds = t3 - t2

    sk, _ = generate_keypair()
    checkpoint = sign_checkpoint(
        signing_key=sk,
        log_id="bharat-trust-log-v1",
        tree_size=n_records,
        root_hash=root_hash,
        timestamp="2027-01-15T10:35:00Z",
    )

    sample_indices = sorted(
        {0, n_records // 3, n_records // 2, max(0, n_records - 1)}
    )

    gen_times_ms: list[float] = []
    verify_times_ms: list[float] = []
    proof_lengths: list[int] = []
    all_verified = True

    for idx in sample_indices:
        g0 = time.perf_counter()
        proof = tree.inclusion_proof(idx)
        g1 = time.perf_counter()
        gen_times_ms.append((g1 - g0) * 1000.0)
        proof_lengths.append(len(proof))

        v0 = time.perf_counter()
        ckpt_ok = verify_checkpoint(checkpoint)
        incl_ok = verify_inclusion(
            leaf_hashes[idx], idx, n_records, proof, checkpoint["root_hash"]
        )
        v1 = time.perf_counter()
        verify_times_ms.append((v1 - v0) * 1000.0)
        if not (ckpt_ok and incl_ok):
            all_verified = False

    avg_gen_ms = sum(gen_times_ms) / len(gen_times_ms)
    avg_verify_ms = sum(verify_times_ms) / len(verify_times_ms)
    max_verify_ms = max(verify_times_ms)

    return {
        "n_records": n_records,
        "root_hash": root_hash,
        "record_hash_seconds": round(record_hash_seconds, 4),
        "tree_build_seconds": round(tree_build_seconds, 4),
        "proof_gen_ms": round(avg_gen_ms, 3),
        "proof_hash_count": max(proof_lengths),
        "verify_ms": round(avg_verify_ms, 3),
        "max_verify_ms": round(max_verify_ms, 3),
        "verify_seconds": round(max_verify_ms / 1000.0, 6),
        "all_verified": all_verified,
        "target_under_2s": (max_verify_ms / 1000.0) < 2.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Bharat Trust Log Merkle Tree Benchmark"
    )
    parser.add_argument(
        "--records",
        type=int,
        default=100_000,
        help="Number of synthetic records to benchmark (default: 100000)",
    )
    args = parser.parse_args()

    result = run_benchmark(n_records=args.records)
    print(f"Bharat Trust Log Benchmark ({result['n_records']:,} records)")
    print("-" * 52)
    print(f"Record + Leaf Hashing : {result['record_hash_seconds']:.4f} s")
    print(f"Merkle Tree Build     : {result['tree_build_seconds']:.4f} s")
    print(f"Inclusion Proof Gen   : {result['proof_gen_ms']:.3f} ms")
    print(f"Proof Hash Count      : {result['proof_hash_count']} hashes")
    print(f"Verify (Proof + Sig)  : {result['verify_ms']:.3f} ms (max {result['max_verify_ms']:.3f} ms)")
    print(f"All Verified          : {result['all_verified']}")
    print(f"Under 2.0s Target     : {result['target_under_2s']}")


if __name__ == "__main__":
    main()
