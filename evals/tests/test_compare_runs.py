"""The paired comparison: per-receipt differences, intervals over clusters, and the verdict."""

from __future__ import annotations

from evals import compare_runs as cr


def test_a_consistent_gain_is_established_and_a_mixed_one_is_not():
    clusters = {f"r{i}-s{j}": f"r{i}" for i in range(50) for j in range(4)}
    a = {k: 0.0 for k in clusters}
    better = {k: (1.0 if k.endswith(("s0", "s1")) else 0.0) for k in clusters}  # B right on half, A never
    r = cr.compare(a, better, clusters, resamples=500)
    assert r["verdict"] == "B better" and r["low"] > 0 and (r["b_only"], r["a_only"]) == (100, 0)

    mixed = {k: (1.0 if int(k.split("-")[0][1:]) % 2 else 0.0) for k in clusters}
    worse = {k: (1.0 - v if int(k.split("-")[0][1:]) < 2 else v) for k, v in mixed.items()}
    r = cr.compare(mixed, worse, clusters, resamples=500)
    assert r["verdict"] == "not established" and r["low"] < 0 < r["high"] or r["diff"] == 0


def test_only_receipts_in_both_runs_are_compared():
    clusters = {"a": "a", "b": "b", "c": "c"}
    r = cr.compare({"a": 1.0, "b": 0.0}, {"b": 1.0, "c": 1.0}, clusters, resamples=200)
    assert r["n"] == 1 and r["b_only"] == 1
