#!/usr/bin/env python3
"""The results tables of an experiment, generated from its reports, so no number is typed by hand.

    python evals/summarize_experiment.py EXP-001                 # markdown on stdout
    python evals/summarize_experiment.py EXP-001 --smoke         # the smoke-test reports

Every table is built from evals/reports/runs/<experiment>-<stage>-<dataset>/ (metrics.json, the
latency probe's latency.json and end_to_end.json, serving.json). Percentages carry 95 % bootstrap
intervals in brackets; a dash means the report does not exist yet. The tables go into the
experiment's document (docs/experiments/EXP-00N-*.md) together with the analysis.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from evals.run_matrix import (  # noqa: E402
    LATENCY_DATASET,
    experiment_file,
    load_id,
    load_matrix,
    load_users,
    needs,
    probe_id,
    run_id,
)
from evals.runner import REPORTS_ROOT  # noqa: E402

FIELDS = [("merchant_name", "Merchant"), ("merchant_vat_id", "ΑΦΜ"), ("issue_date", "Date"), ("total", "Total"),
          ("items", "Items"), ("vat_breakdown", "VAT lines"), ("mydata_mark", "ΜΑΡΚ")]


def _read(path: Path) -> dict[str, Any] | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def pct(est: dict[str, Any] | None) -> str:
    if not est or est.get("value") is None or est.get("n", 1) == 0:
        return "–"
    return f"{100 * est['value']:.1f} [{100 * est['low']:.1f}, {100 * est['high']:.1f}]"


def sec(stats: dict[str, Any] | None, key: str = "p50") -> str:
    if not stats or not stats.get("n"):
        return "–"
    lo, hi = stats[f"{key}_ci"]
    return f"{stats[key]:.2f} [{lo:.2f}, {hi:.2f}]"


def num(value: Any, fmt: str = "{:.2f}") -> str:
    return "–" if value is None else fmt.format(value)


class Experiment:
    def __init__(self, name: str, smoke: bool, root: Path = REPORTS_ROOT):
        self.m = load_matrix(experiment_file(name))
        self.name, self.smoke, self.root = self.m["experiment"], smoke, root
        self.datasets = ["gr_synth_dev"] if smoke else self.m["datasets"]
        self.main = "gr_synth_dev" if smoke else LATENCY_DATASET

    def run(self, stage: str, dataset: str, file: str = "metrics.json") -> dict[str, Any] | None:
        return _read(self.root / run_id(self.name, stage, dataset, self.smoke) / file)

    def probe(self, stage: str, file: str) -> dict[str, Any] | None:
        return _read(self.root / probe_id(self.name, stage, self.smoke) / file)

    def load(self, stage: str, users: int, file: str) -> dict[str, Any] | None:
        return _read(self.root / load_id(self.name, stage, users, self.smoke) / file)

    def stages(self, kind: str) -> list[dict[str, Any]]:
        if kind == "ocr":
            return [s for s in self.m["stages"] if not s.get("serve")]
        return [s for s in self.m["stages"] if s.get("serve") and s.get("latency_probe", True)]


def ocr_table(x: Experiment) -> str:
    rows = ["| OCR stage | Device | CER | CER, folded | One receipt p50 (s) | p95 (s) | Throughput (receipts/s) "
            "| GPU memory, card total (GB) | Peak RAM (GB) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for s in x.stages("ocr"):
        m, lat, srv = x.run(s["id"], x.main), x.probe(s["id"], "latency.json"), x.probe(s["id"], "serving.json")
        device = "GPU" if s.get("runs_on") == "GPU" else "CPU"
        thr = (m or {}).get("latency_s", {})
        rows.append(f"| `{s['id']}` | {device} | {pct((m or {}).get('cer', {}).get('all'))} | "
                    f"{pct((m or {}).get('cer_folded', {}).get('all'))} | {sec(lat)} | {sec(lat, 'p95')} | "
                    f"{num(thr.get('throughput_per_s'))} (×{thr.get('concurrency', '–')}) | "
                    f"{num((srv or {}).get('gpu_used_gb'))} | {num((srv or {}).get('ram_peak_gb'))} |")
    return "\n".join(rows)


def extraction_table(x: Experiment, dataset: str) -> str:
    rows = ["| Stage | Valid JSON | **All critical correct** | " + " | ".join(n for _, n in FIELDS) + " |",
            "|---|---:|---:|" + "---:|" * len(FIELDS)]
    for s in x.stages("model"):
        m = x.run(s["id"], dataset) or {}
        f = m.get("fields", {})
        cells = [pct(f.get(k, {}).get("accuracy")) for k, _ in FIELDS]
        rows.append(f"| `{s['id']}` | {pct(m.get('valid_output'))} | **{pct(m.get('all_critical_correct'))}** | "
                    + " | ".join(cells) + " |")
    return "\n".join(rows)


def severity_table(x: Experiment) -> str:
    rows = ["| Stage | 0 clean | 1 light | 2 photo | 3 faded |", "|---|---:|---:|---:|---:|"]
    for s in x.stages("model"):
        sev = ((x.run(s["id"], x.main) or {}).get("breakdowns") or {}).get("severity", {})
        rows.append(f"| `{s['id']}` | " + " | ".join(pct(sev.get(str(i), {}).get("all_critical_correct"))
                                                  for i in range(4)) + " |")
    return "\n".join(rows)


def speed_table(x: Experiment) -> str:
    rows = ["| Stage | OCR from | Model, one receipt p50 (s) | **End to end p50 (s)** | End to end p95 (s) "
            "| Throughput (receipts/s) | Server start (s) | Peak RAM (GB) |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for s in x.stages("model"):
        lat, e2e, srv = (x.probe(s["id"], f) for f in ("latency.json", "end_to_end.json", "serving.json"))
        thr = ((x.run(s["id"], x.main) or {}).get("latency_s") or {})
        src = needs(s)[0] if needs(s) else "–"
        rows.append(f"| `{s['id']}` | `{src}` | {sec(lat)} | **{sec((e2e or {}).get('end_to_end_s'))}** | "
                    f"{sec((e2e or {}).get('end_to_end_s'), 'p95')} | {num(thr.get('throughput_per_s'))} "
                    f"(×{thr.get('concurrency', '–')}) | {num((srv or {}).get('startup_s'), '{:.0f}')} | "
                    f"{num((srv or {}).get('ram_peak_gb'))} |")
    return "\n".join(rows)


def users_table(x: Experiment) -> str:
    """One row per stage and number of users at once: the one-user row is the latency probe, the others the
    load probe. The KV pool column is vLLM's own count of typical-length requests its cache holds at once."""
    rows = ["| Stage | Users at once | Receipt p50 (s) | Receipt p95 (s) | Throughput (receipts/s) | Errors "
            "| KV pool holds (requests) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for s in x.stages("model"):
        kv = (x.probe(s["id"], "serving.json") or {}).get("kv_max_concurrency")
        for n in [1, *load_users(s, x.m)]:
            lat = x.probe(s["id"], "latency.json") if n == 1 else x.load(s["id"], n, "latency.json")
            m = (x.probe(s["id"], "metrics.json") if n == 1 else x.load(s["id"], n, "metrics.json")) or {}
            rows.append(f"| `{s['id']}` | {n} | {sec(lat)} | {sec(lat, 'p95')} | "
                        f"{num((m.get('latency_s') or {}).get('throughput_per_s'))} | {num(m.get('errors'), '{}')} | "
                        f"{num(kv, '{:.1f}')} |")
    return "\n".join(rows)


def code_versions(x: Experiment) -> str:
    """Every commit the reports were written from, with how many each. A long run that is stopped,
    fixed and resumed writes its reports from several commits; naming only one would hide that."""
    counts: dict[str, int] = {}
    for s in x.m["stages"]:
        cfgs = [x.run(s["id"], d, "config.json") for d in s.get("datasets") or x.datasets]
        if s.get("latency_probe", True):
            cfgs.append(x.probe(s["id"], "config.json"))
        for cfg in filter(None, cfgs):
            git = cfg.get("git") or {}
            key = git.get("commit", "")[:12] + (" (uncommitted changes)" if git.get("dirty") else "")
            counts[key] = counts.get(key, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: -kv[1])
    return ", ".join(f"`{k}` ({n} report{'' if n == 1 else 's'})" for k, n in ranked)


def environment(x: Experiment) -> str:
    configs = [c for s in x.m["stages"]
               for c in (x.probe(s["id"], "config.json"), x.run(s["id"], x.main, "config.json")) if c]
    for cfg in sorted(configs, key=lambda c: bool(((c.get("environment") or {}).get("hardware") or {}).get("gpu")),
                      reverse=True):  # prefer a report written where the GPU was visible
        hw = (cfg.get("environment") or {}).get("hardware")
        if hw:
            gpu = hw.get("gpu") or {}
            return (f"Measured on: {hw.get('cpu')} ({hw.get('cpu_count')} threads), {hw.get('ram_gb')} GB RAM, "
                    f"{gpu.get('name')} ({gpu.get('memory')}, driver {gpu.get('driver')}). "
                    f"Code: {code_versions(x)}.")
    return "Measured on: – (no report carries a hardware fingerprint yet)."


def report(name: str, smoke: bool = False) -> str:
    x = Experiment(name, smoke)
    parts = [f"## Results tables ({'smoke test' if smoke else 'full run'}), generated by "
             f"`python evals/summarize_experiment.py {name}{' --smoke' if smoke else ''}`", "", environment(x), "",
             f"### OCR engines ({x.main})", "", ocr_table(x), ""]
    for d in x.datasets:
        parts += [f"### Extraction accuracy, {d} (%)", "", extraction_table(x, d), ""]
    parts += [f"### All critical fields correct by degradation level, {x.main} (%)", "", severity_table(x), "",
              f"### Speed and resources (latency probe: {'1' if smoke else '10'} receipts per level of "
              f"{'gr_synth_dev' if smoke else LATENCY_DATASET}, one at a time, after a warm-up)", "",
              speed_table(x), ""]
    if x.m.get("load_users"):
        parts += [f"### Several users at once (the same receipts; {', '.join(map(str, x.m['load_users']))} users "
                  "send them together, each waiting for its answer)", "", users_table(x), ""]
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("experiment")
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args(argv)
    print(report(args.experiment, args.smoke))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
