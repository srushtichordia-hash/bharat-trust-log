"""Tests for the Merkle tree benchmark harness."""

from __future__ import annotations

from bench.benchmark import run_benchmark


def test_benchmark_1000_records() -> None:
    result = run_benchmark(n_records=1000)

    assert result["n_records"] == 1000
    assert len(result["root_hash"]) == 64
    assert result["all_verified"] is True
    assert result["target_under_2s"] is True
    assert result["verify_seconds"] < 2.0
    # 2^9 < 1000 <= 2^10, so inclusion proof has at most 10 hashes
    assert 9 <= result["proof_hash_count"] <= 10
    assert result["tree_build_seconds"] >= 0.0
    assert result["proof_gen_ms"] >= 0.0
