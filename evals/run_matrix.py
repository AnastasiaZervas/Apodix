#!/usr/bin/env python3
"""Run one experiment (evals/experiments/EXP-00N.yaml): serve -> evaluate -> stop, stage by stage.

Each experiment has its own file, reports and decision; the next one is set up after its results.

    python evals/run_matrix.py --experiment EXP-001 --dry-run   # the plan: stages, servers, run ids
    python evals/run_matrix.py --experiment EXP-001 --smoke     # 5 dev receipts per stage (…-smoke reports)
    python evals/run_matrix.py --experiment EXP-001             # everything; rerun to resume
    python evals/run_matrix.py --experiment EXP-001 --only p1-greek_ocr-qwen35-2b

The GPU server is always stopped when a stage ends, also on errors and Ctrl+C. A stage
that fails is recorded and the matrix moves on; the exit code says whether any failed.
"""

from __future__ import annotations

import argparse
import gc
import json
import re
import sys
import time
import traceback
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from evals import attacks  # noqa: E402,F401  (registers the 'injected' OCR engine for security stages)
from evals.runner import REPORTS_ROOT, dataset_info, latency_stats, make_predictor, run  # noqa: E402
from scripts import serve  # noqa: E402

EXPERIMENTS = ROOT / "evals" / "experiments"
SMOKE_LIMIT = 5

# Speed protocol (docs/experiments/README.md): besides the throughput of the full run (concurrent
# requests), every stage gets a latency probe: the same fixed receipts, one at a time, after a warm-up.
LATENCY_DATASET = "gr_synth_test"
LATENCY_PER_SEVERITY = 10  # 40 receipts, 10 per degradation level
LATENCY_WARMUP = 3
PROGRESS_EVERY_S = 30  # a progress line per running dataset at most this often (evals.runner.Progress)


def experiment_file(name: str) -> Path:
    path = EXPERIMENTS / f"{name}.yaml"
    if not path.exists():
        known = ", ".join(sorted(p.stem for p in EXPERIMENTS.glob("*.yaml")))
        raise SystemExit(f"unknown experiment {name!r}; known: {known}")
    return path


def load_matrix(path: Path) -> dict[str, Any]:
    m = yaml.safe_load(path.read_text(encoding="utf-8"))
    if m["experiment"] != path.stem:
        raise SystemExit(f"{path.name} declares experiment {m['experiment']!r}")
    ids = [s["id"] for s in m["stages"]]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate stage ids in the matrix")
    return m


def run_id(experiment: str, stage: str, dataset: str, smoke: bool) -> str:
    return f"{experiment}-{stage}-{dataset}{'-smoke' if smoke else ''}"


def resolve(value: Any, experiment: str, datasets: list[str], smoke: bool) -> Any:
    """Replace "@stage" with the run ids of that stage, one per dataset."""
    if isinstance(value, str) and value.startswith("@"):
        return [run_id(experiment, value[1:], d, smoke) for d in datasets]
    if isinstance(value, dict):
        return {k: resolve(v, experiment, datasets, smoke) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve(v, experiment, datasets, smoke) for v in value]
    return value


def stage_params(stage: dict[str, Any], experiment: str, datasets: list[str], smoke: bool) -> dict[str, Any]:
    params = resolve(dict(stage.get("params") or {}), experiment, datasets, smoke)
    if stage.get("serve"):  # the stage talks to the model it serves
        p = serve.profile(stage["serve"])
        params.setdefault("model", p["name"])  # the served model name is the profile name
        params.setdefault("revision", p["revision"])
        params.setdefault("base_url", f"http://127.0.0.1:{serve.PORT}/v1")
    return params


MAX_CRASH_SHARE = 0.05  # a run where the code crashed on more samples than this is not finished: it is rerun


def done(rid: str, root: Path | None = None) -> bool:
    """A run counts as finished only if it exists and the system worked on almost every sample.

    Only crashes count (a missing dependency, a dead server): they leave a report too, and treating
    it as finished would skip the run forever and feed empty transcripts to later stages. A method
    that answers badly (the OCR finds no text, the model writes no valid JSON) has produced a
    result: those samples are scored as wrong, and the run is finished. Reports written before
    crashes were counted fall back to all errors."""
    path = (root or REPORTS_ROOT) / rid / "metrics.json"
    if not path.exists():
        return False
    m = json.loads(path.read_text(encoding="utf-8"))
    samples, crashes = int(m.get("samples", 0)), int(m.get("crashes", m.get("errors", 0)))
    return samples > 0 and crashes <= MAX_CRASH_SHARE * samples


def latency_ids(dataset: str, per_severity: int) -> list[str]:
    """The probe's fixed receipts: the first `per_severity` of each degradation level, in id order."""
    from evals.datasets.common import load

    by_level: dict[Any, list[str]] = {}
    for s in sorted(load(dataset), key=lambda s: s.id):
        by_level.setdefault(s.meta.get("severity"), []).append(s.id)
    return [i for level in sorted(by_level, key=str) for i in by_level[level][:per_severity]]


def probe_id(experiment: str, stage: str, smoke: bool) -> str:
    return f"{experiment}-{stage}-latency{'-smoke' if smoke else ''}"


def load_id(experiment: str, stage: str, users: int, smoke: bool) -> str:
    return f"{experiment}-{stage}-load{users}{'-smoke' if smoke else ''}"


def load_users(stage: dict[str, Any], matrix: dict[str, Any]) -> list[int]:
    """The load probe: the latency probe's receipts sent by this many users at once, each waiting for its
    answer before sending the next, so each receipt's time is what one user waits for while the others share
    the server. Reported beside the one-user numbers, never a gate. Set per experiment (`load_users`) or per
    stage; none for a stage without a latency probe."""
    if not stage.get("latency_probe", True):
        return []
    return [int(n) for n in stage.get("load_users", matrix.get("load_users", []))]


def end_to_end(stage: dict[str, Any], experiment: str, rid: str, smoke: bool) -> dict[str, Any] | None:
    """Single-user latency of a pipeline that replays cached OCR: per receipt, the OCR stage's probe
    time plus this stage's probe time (model, parsing, checks), on the same receipts."""
    refs = needs(stage)
    if len(refs) != 1:
        return None
    src = REPORTS_ROOT / probe_id(experiment, refs[0], smoke) / "raw" / "predictions.jsonl"
    own = REPORTS_ROOT / rid / "raw" / "predictions.jsonl"
    if not (src.exists() and own.exists()):
        return None
    ocr = {r["sample_id"]: r["latency_s"] for r in map(json.loads, src.read_text(encoding="utf-8").splitlines())}
    rows = [r for r in map(json.loads, own.read_text(encoding="utf-8").splitlines()) if r["sample_id"] in ocr]
    total = [ocr[r["sample_id"]] + r["latency_s"] for r in rows]
    return {"ocr_stage": refs[0], "end_to_end_s": latency_stats(total),
            "ocr_s": latency_stats([ocr[r["sample_id"]] for r in rows]),
            "rest_s": latency_stats([r["latency_s"] for r in rows])}


def first_error(rid: str, root: Path | None = None) -> str:
    """The first crash of a run (else the first error), so a failed stage says why, not only how often."""
    path = (root or REPORTS_ROOT) / rid / "raw" / "predictions.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] \
        if path.exists() else []
    errors = [r for r in rows if r.get("error")]
    crashed = [r for r in errors if r.get("crashed")]
    return (crashed or errors or [{"error": "unknown"}])[0]["error"]


def local_peaks() -> dict[str, Any]:
    """A stage that uses the GPU from this process (no server): its peak RAM and the GPU memory in use."""
    import resource

    ram_peak = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2, 2)  # ru_maxrss is in KiB
    out: dict[str, Any] = {"profile": None, "ram_peak_gb": ram_peak, "ram_limit_gb": None, "gpu_used_gb": None}
    try:
        total, free = serve.gpu_memory_gb()
        out["gpu_used_gb"] = round(total - free, 2)
    except SystemExit:
        pass
    return out


def needs(stage: dict[str, Any]) -> list[str]:
    """The stage ids this stage reads through "@stage" references (e.g. cached OCR transcripts)."""
    return re.findall(r'"@([\w.-]+)"', json.dumps(stage.get("params") or {}))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--experiment", required=True, help="e.g. EXP-001 (evals/experiments/EXP-001.yaml)")
    ap.add_argument("--only", action="append", default=[], help="run only these stage ids (repeatable)")
    ap.add_argument("--datasets", nargs="+", help="override the matrix datasets")
    ap.add_argument("--smoke", action="store_true", help=f"{SMOKE_LIMIT} gr_synth_dev samples per stage")
    ap.add_argument("--force", action="store_true", help="rerun stages that already have a report")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--reserve-gb", type=float, default=serve.DEFAULT_RESERVE_GB,
                    help="GPU memory kept free for the desktop")
    args = ap.parse_args(argv)

    m = load_matrix(experiment_file(args.experiment))
    exp = m["experiment"]
    datasets = ["gr_synth_dev"] if args.smoke else (args.datasets or m["datasets"])
    stages = [s for s in m["stages"] if not args.only or s["id"] in args.only]
    unknown = set(args.only) - {s["id"] for s in m["stages"]}
    if unknown:
        raise SystemExit(f"unknown stage ids: {sorted(unknown)}")

    failures: list[str] = []
    t_start = time.monotonic()
    for stage in stages:
        sid = stage["id"]
        params = stage_params(stage, exp, datasets, args.smoke)
        # A stage may name its own datasets (e.g. a security stage on GR-Synth test only); a smoke run keeps dev.
        stage_sets = datasets if args.smoke or args.datasets else stage.get("datasets", datasets)
        todo = [d for d in stage_sets if args.force or not done(run_id(exp, sid, d, args.smoke))]
        probe = stage.get("latency_probe", True)
        prid = probe_id(exp, sid, args.smoke)
        probe_set = "gr_synth_dev" if args.smoke else LATENCY_DATASET
        probe_todo = probe and (args.force or not done(prid))
        loads = [n for n in load_users(stage, m) if args.force or not done(load_id(exp, sid, n, args.smoke))]
        load_ids = [load_id(exp, sid, n, args.smoke) for n in loads]
        per_level = 1 if args.smoke else LATENCY_PER_SEVERITY
        workers = int(stage.get("workers", m.get("workers", 1)))
        print(f"\n== {sid}: {stage['strategy']}"
              f"{' on ' + stage['serve'] if stage.get('serve') else ' (' + stage.get('runs_on', 'CPU') + ')'}, "
              f"datasets {todo or 'all done'}, latency probe {'to run' if probe_todo else 'done' if probe else 'off'}"
              + (f", load probe at {', '.join(map(str, loads))} users" if loads else ""), file=sys.stderr)
        if args.dry_run:
            print(json.dumps({"stage": sid, "serve": stage.get("serve"), "strategy": stage["strategy"],
                              "params": params, "workers": workers,
                              "runs": [run_id(exp, sid, d, args.smoke) for d in todo] + ([prid] if probe_todo else [])
                              + load_ids}, ensure_ascii=False))
            continue
        if not todo and not probe_todo and not loads:
            continue
        inputs = sorted(set(todo) | ({probe_set} if probe_todo or loads else set()))
        missing = [run_id(exp, ref, d, args.smoke) for ref in needs(stage) for d in inputs
                   if not done(run_id(exp, ref, d, args.smoke))]
        if missing:  # e.g. P1 on greek_ocr transcripts while the greek_ocr stage failed
            failures.append(sid)
            print(f"   SKIPPED {sid}: its input runs are missing or failed: {', '.join(missing)}", file=sys.stderr)
            continue
        try:
            startup_s = None
            if stage.get("serve"):
                t_up = time.monotonic()
                serve.start(stage["serve"], args.reserve_gb, timeout_s=1800)
                startup_s = round(time.monotonic() - t_up, 1)
            for d in todo:
                rid = run_id(exp, sid, d, args.smoke)
                task = dataset_info(d).get("task", "receipt_kie")
                predictor = make_predictor(stage["strategy"], task, **params)
                t0 = time.monotonic()
                result = run(predictor, d, workers=workers, run_id=rid,
                             limit=SMOKE_LIMIT if args.smoke else None, progress_every_s=PROGRESS_EVERY_S)
                print(f"   {rid}: {result.summary['samples']} samples, {result.summary.get('errors', 0)} errors, "
                      f"{time.monotonic() - t0:.0f} s", file=sys.stderr)
                if not done(rid):
                    oom = stage.get("serve") and serve.out_of_memory()
                    oom = " The server ran out of its RAM limit." if oom else ""
                    raise RuntimeError(f"{rid}: the code crashed on too many samples; "
                                       f"first error: {first_error(rid)}.{oom}")
            if probe_todo:  # single-user latency: fixed receipts, one at a time, after a warm-up
                predictor = make_predictor(stage["strategy"], dataset_info(probe_set).get("task", "receipt_kie"),
                                           **params)
                result = run(predictor, probe_set, workers=1, run_id=prid, ids=latency_ids(probe_set, per_level),
                             warmup=1 if args.smoke else LATENCY_WARMUP, progress_every_s=PROGRESS_EVERY_S)
                lat = latency_stats([p.latency_s for p in result.predictions])
                (REPORTS_ROOT / prid / "latency.json").write_text(json.dumps(lat, indent=2) + "\n", encoding="utf-8")
                e2e = end_to_end(stage, exp, prid, args.smoke)
                if e2e:
                    (REPORTS_ROOT / prid / "end_to_end.json").write_text(json.dumps(e2e, indent=2) + "\n",
                                                                         encoding="utf-8")
                print(f"   {prid}: one receipt at a time, p50 {lat['p50']:.2f} s, p95 {lat['p95']:.2f} s"
                      + (f"; end to end with {e2e['ocr_stage']}: p50 {e2e['end_to_end_s']['p50']:.2f} s"
                         if e2e else ""), file=sys.stderr)
                if not done(prid):
                    raise RuntimeError(f"{prid}: the code crashed on too many samples; "
                                       f"first error: {first_error(prid)}")
            for n, lid in zip(loads, load_ids, strict=True):  # the same receipts, n users at once
                predictor = make_predictor(stage["strategy"], dataset_info(probe_set).get("task", "receipt_kie"),
                                           **params)
                result = run(predictor, probe_set, workers=n, run_id=lid, ids=latency_ids(probe_set, per_level),
                             warmup=n if args.smoke else LATENCY_WARMUP, progress_every_s=PROGRESS_EVERY_S)
                lat = latency_stats([p.latency_s for p in result.predictions]) | {"users": n}
                (REPORTS_ROOT / lid / "latency.json").write_text(json.dumps(lat, indent=2) + "\n", encoding="utf-8")
                print(f"   {lid}: {n} users at once, p50 {lat['p50']:.2f} s, p95 {lat['p95']:.2f} s, "
                      f"{result.summary.get('errors', 0)} errors", file=sys.stderr)
                if not done(lid):
                    raise RuntimeError(f"{lid}: the code crashed on too many samples; "
                                       f"first error: {first_error(lid)}")
            if stage.get("serve") or stage.get("runs_on") == "GPU":  # measured, not estimated
                peaks = ({"profile": stage["serve"], **serve.resource_peaks()} if stage.get("serve")
                         else local_peaks()) | {"startup_s": startup_s}
                print(f"   server used: RAM peak {peaks['ram_peak_gb']} GB of {peaks['ram_limit_gb']} GB, "
                      f"GPU {peaks['gpu_used_gb']} GB, ready after {startup_s} s", file=sys.stderr)
                for rid in [run_id(exp, sid, d, args.smoke) for d in todo] + ([prid] if probe_todo else []) + load_ids:
                    (REPORTS_ROOT / rid / "serving.json").write_text(json.dumps(peaks, indent=2) + "\n",
                                                                     encoding="utf-8")
        except KeyboardInterrupt:
            print("\ninterrupted: stopping the server", file=sys.stderr)
            if stage.get("serve"):
                serve.stop(quiet=True)
            return 130
        except (Exception, SystemExit) as exc:  # one failed stage must not stop the night's run
            failures.append(sid)
            print(f"   FAILED {sid}: {exc}", file=sys.stderr)
            traceback.print_exc(limit=3, file=sys.stderr)
        finally:
            if stage.get("serve"):
                serve.stop(quiet=True)
            predictor = None  # drop the stage's engines: a GPU OCR session would keep its memory into the next stage
            gc.collect()

    if not args.dry_run:
        print(f"\nfinished in {(time.monotonic() - t_start) / 60:.0f} min; "
              f"{'failed: ' + ', '.join(failures) if failures else 'no failures'}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
