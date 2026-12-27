"""Confirmation run: the whole system through the API, as the phone uses it, at 1, 2 and 3 concurrent users.

    python evals/confirm_system.py --profile qwen35-2b-text --prompt extract-v2 --salvage

The experiments time the OCR and the text model separately and add the two, which holds for one user at
a time. With several users the OCR of one runs on the GPU while the model answers another, and the card
also holds the embedding model of the assistant. This run measures that situation directly:

1. Ballast: a process holds --ballast-gb of GPU memory for the embedding model (chosen later, in EXP-004;
   2.1 GB is Qwen3-Embedding-0.6B, the larger candidate).
2. Text server: started by scripts/serve.py with a reserve for the GPU OCR and the desktop, so vLLM gets
   what is left, as in production.
3. API: the real FastAPI app on 127.0.0.1, with a throwaway token, database and photo folder.
4. Warm-up, then the 40 receipts of the latency probe at each concurrency, through POST /v1/receipts.
   GPU memory is sampled throughout. The answers are scored against the ground truth, as a check that
   the API reads what the experiment measured (it re-encodes every photo as JPEG first).
5. Report: evals/reports/runs/CONFIRM-<label>/results.json and summary.md.

Everything it starts is stopped at the end, also on an error or Ctrl+C.
"""

from __future__ import annotations

import argparse
import json
import resource
import secrets
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from evals import metrics as m  # noqa: E402
from evals.datasets.common import load  # noqa: E402
from evals.run_matrix import LATENCY_DATASET, LATENCY_PER_SEVERITY, LATENCY_WARMUP, latency_ids  # noqa: E402
from evals.runner import REPORTS_ROOT, dataset_info, git_state, hardware, latency_stats  # noqa: E402
from scripts import serve  # noqa: E402

API_PORT = 8090  # not the API's default 8000, so a running API is left alone
OCR_GPU_GB = 1.2  # the live test's budget for the PP-OCRv5 session (measured 0.7 GB)
DESKTOP_GB = 0.5  # serve.py's default reserve


def gpu_used_gb() -> float | None:
    try:
        total, free = serve.gpu_memory_gb()
    except SystemExit:
        return None
    return total - free


class GpuSampler(threading.Thread):
    """GPU memory in use, every half second, while the load runs: the peak is what matters."""

    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.peak = 0.0
        self._halt = threading.Event()  # not `_stop`: threading.Thread uses that name itself

    def run(self) -> None:
        while not self._halt.is_set():
            used = gpu_used_gb()
            if used is not None:
                self.peak = max(self.peak, used)
            self._halt.wait(0.5)

    def stop(self) -> float:
        self._halt.set()
        self.join(timeout=5)
        return round(self.peak, 2)


def start_ballast(gb: float) -> subprocess.Popen[str] | None:
    """A child process that holds `gb` of GPU memory until its stdin closes."""
    if gb <= 0:
        return None
    code = (f"import sys, torch; x = torch.empty(int({gb} * 2**30), dtype=torch.uint8, device='cuda'); "
            "print('ready', flush=True); sys.stdin.read()")
    p = subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    if p.stdout is None or p.stdout.readline().strip() != "ready":
        p.kill()
        raise SystemExit("the GPU ballast did not start (is the CUDA build of torch installed?)")
    return p


def start_api(settings: Any) -> Any:
    import uvicorn
    from app.api.main import create_app

    server = uvicorn.Server(uvicorn.Config(create_app(settings), host="127.0.0.1", port=API_PORT, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    import httpx

    for _ in range(100):
        try:
            if httpx.get(f"http://127.0.0.1:{API_PORT}/health", timeout=1).status_code == 200:
                return server
        except httpx.HTTPError:
            pass
        time.sleep(0.2)
    raise SystemExit("the API did not start")


def upload(client: Any, token: str, path: Path) -> tuple[float, dict[str, Any]]:
    t0 = time.perf_counter()
    r = client.post(f"http://127.0.0.1:{API_PORT}/v1/receipts", headers={"Authorization": f"Bearer {token}"},
                    files={"photo": (path.name, path.read_bytes(), "application/octet-stream")}, timeout=120)
    took = time.perf_counter() - t0
    r.raise_for_status()
    return took, r.json()


def level(client: Any, token: str, samples: list[Any], users: int) -> dict[str, Any]:
    """Every receipt once, `users` requests in flight at a time."""
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=users) as pool:
        results = list(pool.map(lambda s: upload(client, token, s.image), samples))
    wall = time.perf_counter() - t0
    return {"users": users, "latency_s": latency_stats([t for t, _ in results]),
            "throughput_per_s": round(len(samples) / wall, 3), "wall_s": round(wall, 1),
            "answers": [body for _, body in results]}


def score(samples: list[Any], answers: list[dict[str, Any]], fields: list[str]) -> dict[str, Any]:
    scores = [m.score_sample(s.id, s.gold, a.get("read"), fields) for s, a in zip(samples, answers, strict=True)]
    crit = [s.all_critical_correct for s in scores if s.all_critical_correct is not None]
    return {"receipts": len(scores), "valid": sum(s.valid for s in scores),
            "all_critical_correct": sum(crit), "of": len(crit),
            "auto_approved": sum(a.get("status") == "approved" for a in answers),
            "approved_and_wrong": sum(a.get("status") == "approved" and not s.all_critical_correct
                                      for s, a in zip(scores, answers, strict=True)),
            "per_receipt": [per_receipt(smp, sc, a) for smp, sc, a in zip(samples, scores, answers, strict=True)]}


def per_receipt(sample: Any, sc: Any, answer: dict[str, Any]) -> dict[str, Any]:
    """What the API decided for one receipt and why, so an approved-but-wrong receipt can be traced."""
    read = answer.get("read") or {}
    wrong = {f: {"gold": sample.gold.get(f), "read": read.get(f),
                 "confidence": (answer.get("confidence") or {}).get(f)}
             for f in sc.critical_scored if not sc.fields[f].correct}
    return {"id": sample.id, "status": answer.get("status"), "all_critical_correct": sc.all_critical_correct,
            "review_fields": answer.get("review_fields", []), "wrong_critical": wrong}


def summary_md(res: dict[str, Any]) -> str:
    rows = [f"# Confirmation run `{res['label']}`", "",
            f"Pipeline: {res['pipeline']}. Ballast for the embedding model: {res['ballast_gb']} GB. "
            f"Text server ready after {res['server_startup_s']} s.", "",
            "| Users | One receipt p50 (s) | p95 (s) | Throughput (receipts/s) | All critical correct "
            "| Auto-approved | Approved but wrong |",
            "|---:|---:|---:|---:|---:|---:|---:|"]
    for lv in res["levels"]:
        lat, sc = lv["latency_s"], lv["score"]
        rows.append(f"| {lv['users']} | {lat['p50']:.2f} [{lat['p50_ci'][0]:.2f}, {lat['p50_ci'][1]:.2f}] | "
                    f"{lat['p95']:.2f} | {lv['throughput_per_s']:.2f} | {sc['all_critical_correct']}/{sc['of']} | "
                    f"{sc['auto_approved']} | {sc['approved_and_wrong']} |")
    g = res["gpu"]
    rows += ["", f"GPU memory (card total, GB): before {g['before']}, with the ballast {g['with_ballast']}, "
             f"with the text server {g['with_server']}, peak under load {g['peak_under_load']} of {g['total']}.",
             f"Peak RAM of this process (API + OCR): {res['api_process_ram_peak_gb']} GB; "
             f"text server container: {res['server_resources']}."]
    missed = [(lv["users"], r) for lv in res["levels"] for r in lv["score"].get("per_receipt", [])
              if r["status"] == "approved" and not r["all_critical_correct"]]
    if missed:
        rows += ["", "Approved but wrong (users: receipt: field gold → read):", ""]
        rows += [f"- {n}: {r['id']}: " + "; ".join(f"{f} {w['gold']!r} → {w['read']!r}"
                                                   for f, w in r["wrong_critical"].items())
                 for n, r in missed]
    return "\n".join(rows) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--profile", default="qwen35-2b-text", help="vLLM profile of the text model")
    ap.add_argument("--prompt", default="extract-v1")
    ap.add_argument("--salvage", action="store_true")
    ap.add_argument("--ocr", default="ppocr_el")
    ap.add_argument("--users", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--ballast-gb", type=float, default=2.1, help="GPU memory held for the embedding model")
    ap.add_argument("--label", help="report folder name (default: from the settings)")
    ap.add_argument("--smoke", action="store_true", help="4 receipts, one user: checks the plumbing")
    args = ap.parse_args(argv)

    from app.api.settings import Settings
    from pydantic import SecretStr

    label = args.label or f"CONFIRM-{args.profile}-{args.prompt}{'-salvage' if args.salvage else ''}"
    label += "-smoke" if args.smoke else ""
    probe = latency_ids(LATENCY_DATASET, 1 if args.smoke else LATENCY_PER_SEVERITY)
    by_id = {s.id: s for s in load(LATENCY_DATASET)}
    samples = [by_id[i] for i in probe]
    warm = [s for s in sorted(by_id.values(), key=lambda s: s.id) if s.id not in set(probe)][:LATENCY_WARMUP]
    users = [1] if args.smoke else args.users
    fields = dataset_info(LATENCY_DATASET)["scored_fields"]
    total, _ = serve.gpu_memory_gb()
    gpu: dict[str, Any] = {"total": round(total, 2), "before": round(gpu_used_gb() or 0, 2)}
    token = secrets.token_urlsafe(24)
    ballast = api = None
    t_server = None
    try:
        ballast = start_ballast(args.ballast_gb)
        gpu["with_ballast"] = round(gpu_used_gb() or 0, 2)
        print(f"ballast holds {gpu['with_ballast'] - gpu['before']:.2f} GB of GPU memory", file=sys.stderr)
        t0 = time.monotonic()
        serve.start(args.profile, OCR_GPU_GB + DESKTOP_GB, timeout_s=1800)
        t_server = round(time.monotonic() - t0, 1)
        gpu["with_server"] = round(gpu_used_gb() or 0, 2)
        with tempfile.TemporaryDirectory(prefix="apodix-confirm-") as tmp:
            settings = Settings(api_token=SecretStr(token), db_url=f"sqlite:///{tmp}/db.sqlite",
                                image_dir=Path(tmp) / "images", ocr=args.ocr, llm_model=args.profile,
                                llm_base_url=f"http://127.0.0.1:{serve.PORT}/v1", prompt=args.prompt,
                                salvage=args.salvage)
            settings.image_dir.mkdir(parents=True)
            api = start_api(settings)
            import httpx

            with httpx.Client() as client:
                for s in warm:  # model loading, kernel compilation and caches stay out of the timings
                    upload(client, token, s.image)
                sampler = GpuSampler()
                sampler.start()
                levels = []
                for n in users:
                    lv = level(client, token, samples, n)
                    lv["score"] = score(samples, lv.pop("answers"), fields)
                    print(f"   {n} user(s): p50 {lv['latency_s']['p50']:.2f} s, p95 {lv['latency_s']['p95']:.2f} s, "
                          f"{lv['throughput_per_s']:.2f} receipts/s, all critical correct "
                          f"{lv['score']['all_critical_correct']}/{lv['score']['of']}", file=sys.stderr)
                    levels.append(lv)
                gpu["peak_under_load"] = sampler.stop()
            server_resources = serve.resource_peaks()
    finally:
        if api is not None:
            api.should_exit = True
        serve.stop(quiet=True)
        if ballast is not None:
            ballast.kill()
            ballast.wait()
    res = {"label": label, "at": datetime.now(UTC).isoformat(timespec="seconds"),
           "pipeline": f"{args.ocr} -> {args.profile}, prompt {args.prompt}, salvage {args.salvage}",
           "ballast_gb": args.ballast_gb, "server_startup_s": t_server, "gpu": gpu, "levels": levels,
           "receipts": probe, "server_resources": server_resources,
           "api_process_ram_peak_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2, 2),
           "environment": {"hardware": hardware()}, "git": git_state()}
    out = REPORTS_ROOT / label
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "summary.md").write_text(summary_md(res), encoding="utf-8")
    print(summary_md(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
