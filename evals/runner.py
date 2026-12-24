"""Run a strategy over a dataset, score it and write a reproducible report.

evals/reports/runs/<run_id>/
    summary.md             human-readable results with 95 % confidence intervals
    metrics.json           the same numbers, machine-readable (for comparing runs)
    config.json            git commit, dataset revision or seed, strategy settings, environment
    raw/predictions.jsonl  every prediction and its per-field scores (not tracked: large)
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, is_dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from app.pipeline.confidence import assess
from app.pipeline.strategies import OCR_ENGINES, STRATEGIES, ExtractionResult
from app.schemas import ReceiptExtraction

from evals import metrics as m
from evals.datasets.common import DATA_ROOT, REPO_ROOT, Sample, load

REPORTS_ROOT = REPO_ROOT / "evals" / "reports" / "runs"
# Paths whose changes affect results. Reports are excluded: writing one must not mark the next run dirty.
CODE_PATHS = ("backend", "evals", "scripts", "data/MANIFEST.yaml", "pyproject.toml", "requirements-dev.txt",
              ":(exclude)evals/reports")


# ── Predictors: what the runner calls for each sample ───────────────────────

@dataclass
class Prediction:
    sample_id: str
    extraction: dict | None = None  # receipt tasks
    text: str | None = None  # OCR tasks
    error: str | None = None
    crashed: bool = False  # the predictor raised: a fault of the system, not an answer of the method
    latency_s: float = 0.0
    usage: dict[str, Any] | None = None
    evidence_text: str | None = None  # independent OCR read (P3)
    second_pass: dict[str, Any] | None = None
    confidence: dict[str, float] | None = None  # per critical field, filled in by the runner


class Predictor:
    """Adapter: real strategies only see image bytes; reference predictors may see the gold answer."""

    name: str = "predictor"
    task: str = "receipt_kie"

    def predict(self, sample: Sample) -> Prediction:
        raise NotImplementedError

    def describe(self) -> dict[str, Any]:
        return {"name": self.name}


class StrategyPredictor(Predictor):
    def __init__(self, name: str, **kwargs: Any):
        self.strategy = STRATEGIES[name](**kwargs)
        self.name = name

    def predict(self, sample: Sample) -> Prediction:
        res: ExtractionResult = self.strategy.extract(sample.image.read_bytes())
        ext = res.extraction.model_dump(mode="json") if res.extraction is not None else None
        return Prediction(sample.id, extraction=ext, text=res.ocr_text, error=res.error, usage=res.usage,
                          evidence_text=res.evidence_text, second_pass=res.second_pass)

    def describe(self) -> dict[str, Any]:
        return self.strategy.describe()


class OcrPredictor(Predictor):
    task = "ocr_line"

    def __init__(self, name: str, **kwargs: Any):
        self.engine = OCR_ENGINES[name](**kwargs)
        self.name = name

    def predict(self, sample: Sample) -> Prediction:
        image = sample.image.read_bytes()
        # The image hash lets later runs reuse this transcript (OCR engine "cached").
        return Prediction(sample.id, text=self.engine.read(image),
                          usage={"image_sha256": hashlib.sha256(image).hexdigest()})

    def describe(self) -> dict[str, Any]:
        return self.engine.describe()


class OraclePredictor(Predictor):
    """Returns the gold answer: the harness must score it 100 %. A sanity check, not a baseline."""

    name = "oracle"

    def __init__(self, task: str):
        self.task = task

    def predict(self, sample: Sample) -> Prediction:
        if self.task == "ocr_line":
            return Prediction(sample.id, text=sample.gold["text"])
        return Prediction(sample.id, extraction=ReceiptExtraction.model_validate(sample.gold).model_dump(mode="json"))


class EmptyPredictor(Predictor):
    """Returns nothing: the lower bound every real strategy must beat."""

    name = "empty"

    def __init__(self, task: str):
        self.task = task

    def predict(self, sample: Sample) -> Prediction:
        return Prediction(sample.id, text="") if self.task == "ocr_line" else Prediction(sample.id, extraction={})


class V1RulesOnPrintedText(Predictor):
    """Ablation: v1's rules on the exact printed text of a synthetic receipt, i.e. with a perfect OCR.
    Separates errors of the rules from errors of reading the image."""

    name = "v1_rules_on_printed_text"

    def __init__(self, task: str):
        if task != "receipt_kie":
            raise ValueError(f"{self.name} only applies to receipt datasets")

    def predict(self, sample: Sample) -> Prediction:
        from app.pipeline.strategies.regex_v1 import parse_text

        if "text" not in sample.meta:
            raise ValueError("needs the printed text (synthetic datasets only)")
        return Prediction(sample.id, extraction=parse_text(sample.meta["text"]).model_dump(mode="json"))


REFERENCE_PREDICTORS: dict[str, Callable[[str], Predictor]] = {
    "oracle": OraclePredictor,
    "empty": EmptyPredictor,
    "v1_rules_on_printed_text": V1RulesOnPrintedText,
}


def make_predictor(name: str, task: str, **kwargs: Any) -> Predictor:
    if name in REFERENCE_PREDICTORS:
        return REFERENCE_PREDICTORS[name](task)
    if task == "ocr_line" or (name in OCR_ENGINES and name not in STRATEGIES):
        if name not in OCR_ENGINES:
            raise KeyError(f"unknown OCR engine {name!r}; known: {sorted(OCR_ENGINES) + sorted(REFERENCE_PREDICTORS)}")
        return OcrPredictor(name, **kwargs)
    if name not in STRATEGIES:
        raise KeyError(f"unknown strategy {name!r}; known: {sorted(STRATEGIES) + sorted(REFERENCE_PREDICTORS)}")
    return StrategyPredictor(name, **kwargs)


# ── Running ─────────────────────────────────────────────────────────────────

def safe_workers(requested: int) -> int:
    """Never more parallel requests than the machine can take while staying usable: two cores stay free."""
    cap = max(1, (os.cpu_count() or 2) - 2)
    if requested > cap:
        print(f"workers lowered from {requested} to {cap} (keeps two CPU cores free)", file=sys.stderr)
    return max(1, min(requested, cap))


def _timed(predictor: Predictor, sample: Sample) -> Prediction:
    t0 = time.perf_counter()
    try:
        pred = predictor.predict(sample)
    except Exception as exc:  # a crash on one sample is a scored failure, not a stopped run
        pred = Prediction(sample.id, error=f"{type(exc).__name__}: {exc}", crashed=True)
    pred.latency_s = time.perf_counter() - t0
    return pred


def resident_mb() -> float | None:
    """This process's resident memory (Linux), or None where /proc is not there."""
    try:
        with open("/proc/self/status", encoding="ascii") as fh:
            for line in fh:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) / 1024
    except OSError:
        pass
    return None


class Progress:
    """A line on stderr at most every `every_s` seconds while a run is going, and one at the end.

    A full run is hours of stages that otherwise print nothing between their first and last line:
    this shows that it is moving, how fast, what is left and how much memory it holds. It prints,
    it does not measure: the timings in the report come from the predictions alone."""

    def __init__(self, label: str, total: int, every_s: float, out: Any = None) -> None:
        self.label, self.total, self.every_s = label, total, every_s
        self.out = out if out is not None else sys.stderr
        self.done = self.errors = 0
        self.t0 = self.last = time.monotonic()
        self._lock = threading.Lock()

    def tick(self, pred: Prediction) -> None:
        with self._lock:
            self.done += 1
            self.errors += pred.error is not None
            now = time.monotonic()
            if self.done == self.total or now - self.last >= self.every_s:
                self.last = now
                self.out.write(self.line(now) + "\n")
                self.out.flush()

    def line(self, now: float) -> str:
        elapsed = now - self.t0
        per = elapsed / self.done if self.done else 0.0
        left = per * (self.total - self.done)
        rss = resident_mb()
        parts = [f"   … {self.label}  {self.done}/{self.total}", f"{per:.1f} s/receipt",
                 f"done in {elapsed / 60:.1f} min" if self.done == self.total else
                 f"~{left:.0f} s left" if left < 90 else f"~{left / 60:.0f} min left",
                 None if rss is None else f"RAM {rss:.0f} MB" if rss < 1024 else f"RAM {rss / 1024:.1f} GB",
                 f"{self.errors} errors"]
        return " · ".join(p for p in parts if p)


def dataset_info(name: str, data_root: Path = DATA_ROOT) -> dict[str, Any]:
    for d in (data_root / "processed" / name, data_root / "synthetic" / name):
        if (d / "INFO.json").exists():
            return json.loads((d / "INFO.json").read_text(encoding="utf-8"))
    raise FileNotFoundError(f"no INFO.json for dataset {name!r}")


def git_state() -> dict[str, Any]:
    def run(*args: str) -> str:
        try:
            return subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            return ""

    return {
        "commit": run("rev-parse", "HEAD").strip() or None,
        # Modified or new files in the code that produced the numbers (not the whole working tree).
        "dirty": bool(run("status", "--porcelain", "--", *CODE_PATHS).strip()),
    }


@dataclass
class RunResult:
    run_id: str
    dataset: str
    predictor: str
    task: str
    predictions: list[Prediction]
    scores: list[m.SampleScore]
    summary: dict[str, Any]
    wall_s: float
    out_dir: Path | None = None


def _cluster(sample: Sample) -> str:
    # The four degradation levels of one synthetic receipt are one statistical unit.
    return f"r{sample.meta['receipt']}" if "receipt" in sample.meta else sample.id


def run(
    predictor: Predictor,
    dataset: str,
    *,
    limit: int | None = None,
    workers: int = 1,
    run_id: str | None = None,
    data_root: Path = DATA_ROOT,
    reports_root: Path | None = REPORTS_ROOT,
    resamples: int = 2000,
    ids: Sequence[str] | None = None,
    warmup: int = 0,
    progress_every_s: float | None = None,
) -> RunResult:
    """Run `predictor` on `dataset` and score it.

    `ids` restricts the run to those samples, in that order (the latency probe's fixed subset).
    `warmup` predictions on the first samples are made before timing starts and are discarded:
    the first calls load models, compile kernels and fill caches, and are not what a user waits for.
    `progress_every_s` prints a progress line on stderr at most that often (off by default)."""
    info = dataset_info(dataset, data_root)
    task = info.get("task", "receipt_kie")
    if isinstance(predictor, OcrPredictor) and task == "receipt_kie":
        task = "ocr_page"  # an OCR engine on whole receipts, scored against the printed text
    elif task != predictor.task:
        raise ValueError(f"{predictor.name} is a {predictor.task} predictor but {dataset} is a {task} dataset")
    samples = load(dataset, data_root=data_root, limit=limit)
    if ids is not None:
        by_id = {s.id: s for s in samples}
        missing = [i for i in ids if i not in by_id]
        if missing:
            raise KeyError(f"{dataset} has no samples {missing[:5]}")
        samples = [by_id[i] for i in ids]
    if task == "ocr_page" and not all("text" in s.meta for s in samples):
        task = "ocr_transcribe"  # public datasets: no printed text to score against; transcripts are kept for reuse
    fields: list[str] = info["scored_fields"]

    workers = safe_workers(workers)
    for s in samples[:warmup]:
        _timed(predictor, s)  # not kept: model loading and first-call costs stay out of the timings
    progress = Progress(f"{predictor.name} · {dataset}", len(samples), progress_every_s) \
        if progress_every_s else None

    def one(sample: Sample) -> Prediction:
        pred = _timed(predictor, sample)
        if progress is not None:
            progress.tick(pred)
        return pred

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        predictions = list(pool.map(one, samples))
    wall = time.perf_counter() - t0

    if task == "ocr_transcribe":
        scores: list[m.SampleScore] = []
        summary = {"samples": len(samples)}
    elif task in ("ocr_line", "ocr_page"):
        scores = []
        summary = summarize_ocr(samples, predictions) if task == "ocr_line" else summarize_ocr_page(
            samples, predictions, resamples=resamples)
    else:
        scores = [
            m.score_sample(s.id, s.gold, p.extraction, fields, cluster=_cluster(s),
                           receipt_text=s.meta.get("text"), meta=s.meta)
            for s, p in zip(samples, predictions, strict=True)
        ]
        summary = m.summarize(scores, fields, resamples=resamples)
        summary["breakdowns"] = breakdowns(scores, resamples=resamples)
        for p in predictions:
            p.confidence = field_confidence(p, info.get("reference_date"))
        returned = {p.sample_id: {k for k, v in (p.extraction or {}).items() if v not in (None, "", [])}
                    for p in predictions}
        cal = m.calibration(scores, {p.sample_id: p.confidence for p in predictions if p.confidence is not None},
                            returned=returned, resamples=resamples)
        if cal is not None:
            summary["calibration"] = cal
    summary["latency_s"] = latency(predictions, wall) | {"concurrency": workers, "warmup": warmup}
    summary["errors"] = sum(p.error is not None for p in predictions)  # every unanswered sample, scored as wrong
    summary["crashes"] = sum(p.crashed for p in predictions)  # of those, the ones where the code raised

    run_id = run_id or f"{datetime.now(UTC):%Y%m%d-%H%M%S}-{predictor.name}-{dataset}"
    result = RunResult(run_id, dataset, predictor.name, task, predictions, scores, summary, wall)
    if reports_root is not None:
        result.out_dir = write_report(result, info, predictor, reports_root, limit=limit, workers=workers)
    return result


def field_confidence(pred: Prediction, reference_date: str | None) -> dict[str, float] | None:
    """Per-field confidence exactly as the API would compute it (app.pipeline.confidence.assess).

    Evidence: the independent OCR read when the strategy made one, else its own transcript.
    The date-range check runs against the dataset's reference date, and is skipped for public
    datasets (their receipts are years old, which says nothing about a misread date)."""
    if pred.extraction is None:
        return None
    independent = pred.evidence_text is not None
    report = assess(
        ReceiptExtraction.model_validate(pred.extraction),
        ocr_text=pred.evidence_text if independent else pred.text,
        ocr_independent=independent,
        second_pass=pred.second_pass,
        today=date.fromisoformat(reference_date) if reference_date else None,
        check_date_range=reference_date is not None,
    )
    return {name: fc.score for name, fc in report.fields.items()}


def summarize_ocr(samples: Sequence[Sample], preds: Sequence[Prediction]) -> dict[str, Any]:
    rows = [(s.meta.get("script_class", "all"), s.gold["text"], p.text or "") for s, p in zip(samples, preds,
                                                                                                strict=True)]
    groups = sorted({r[0] for r in rows})

    def with_ci(folded: bool) -> dict[str, m.Estimate]:
        out = {g: m.cer_estimate([(gold, pred) for grp, gold, pred in rows if grp == g], folded) for g in groups}
        out["all"] = m.cer_estimate([(gold, pred) for _, gold, pred in rows], folded)
        return out

    return {
        "samples": len(samples),
        "cer": with_ci(False),
        "cer_folded": with_ci(True),
        "groups": {g: sum(1 for r in rows if r[0] == g) for g in groups},
    }


def summarize_ocr_page(samples: Sequence[Sample], preds: Sequence[Prediction], resamples: int = 2000
                       ) -> dict[str, Any]:
    """CER of whole-receipt transcripts against the printed text, by degradation level."""
    pairs = [(str(s.meta.get("severity", "all")), s.meta["text"], p.text or "", _cluster(s))
             for s, p in zip(samples, preds, strict=True)]
    groups = sorted({r[0] for r in pairs})

    def with_ci(view: Callable[[str], str]) -> dict[str, m.Estimate]:
        rows = [(g, view(gold), view(pred), c) for g, gold, pred, c in pairs]
        out = {}
        for g in groups + ["all"]:
            sel = [r for r in rows if g in ("all", r[0])]
            out[g] = m.cer_estimate([(r[1], r[2]) for r in sel], clusters=[r[3] for r in sel], resamples=resamples)
        return out

    return {"samples": len(samples), "group_by": "severity", "cer": with_ci(m.normalize_page),
            "cer_folded": with_ci(m.content_page), "groups": {g: sum(1 for r in pairs if r[0] == g) for g in groups}}


def latency_stats(seconds: Sequence[float], *, resamples: int = 2000, seed: int = 0) -> dict[str, Any]:
    """p50 and p95 with 95 % bootstrap intervals: a latency claim with its uncertainty."""
    import numpy as np

    x = np.asarray(sorted(seconds), dtype=float)
    if x.size == 0:
        return {"n": 0}
    rng = np.random.default_rng(seed)
    boot = rng.choice(x, size=(resamples, x.size), replace=True)
    out: dict[str, Any] = {"n": int(x.size), "mean": float(x.mean())}
    for name, q in (("p50", 50), ("p95", 95)):
        qs = np.percentile(boot, q, axis=1)
        out[name] = float(np.percentile(x, q))
        out[f"{name}_ci"] = [float(np.percentile(qs, 2.5)), float(np.percentile(qs, 97.5))]
    return out


def hardware() -> dict[str, Any]:
    """What the timings were measured on. Best effort: a field that cannot be read is None."""
    def first(path: str, key: str) -> str | None:
        try:
            for line in Path(path).read_text().splitlines():
                if line.startswith(key):
                    return line.split(":", 1)[1].strip()
        except OSError:
            pass
        return None

    gpu = None
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=10, check=True).stdout.strip().splitlines()
        name, driver, mem = (f.strip() for f in out[0].split(","))
        gpu = {"name": name, "driver": driver, "memory": mem}
    except (OSError, subprocess.SubprocessError, IndexError, ValueError):
        pass
    ram_kb = first("/proc/meminfo", "MemTotal")
    return {"cpu": first("/proc/cpuinfo", "model name"), "cpu_count": os.cpu_count(),
            "ram_gb": round(int(ram_kb.split()[0]) / 1024**2, 1) if ram_kb else None, "gpu": gpu}


def latency(preds: Sequence[Prediction], wall: float) -> dict[str, float]:
    lat = sorted(p.latency_s for p in preds)
    if not lat:
        return {}
    p95 = lat[min(len(lat) - 1, round(0.95 * (len(lat) - 1)))]
    return {"p50": statistics.median(lat), "p95": p95, "mean": statistics.fmean(lat),
            "throughput_per_s": len(lat) / wall if wall > 0 else float("nan")}


def breakdowns(scores: Sequence[m.SampleScore], resamples: int = 2000) -> dict[str, dict[str, Any]]:
    """All-critical-correct and total accuracy per value of meta keys that explain errors."""
    out: dict[str, dict[str, Any]] = {}
    for key in ("severity", "layout", "paper_width_chars", "font"):
        groups: dict[str, list[m.SampleScore]] = {}
        for s in scores:
            if key in s.meta:
                groups.setdefault(str(s.meta[key]), []).append(s)
        if len(groups) < 2:
            continue
        table = {}
        for g, members in sorted(groups.items()):
            crit = [s for s in members if s.all_critical_correct is not None]
            tot = [s for s in members if "total" in s.fields and not s.fields["total"].absent_in_gold]
            table[g] = {
                "n": len(members),
                "all_critical_correct": m.bootstrap([float(s.all_critical_correct) for s in crit],
                                                    [s.cluster for s in crit], resamples=resamples),
                "total_accuracy": m.bootstrap([float(s.fields["total"].correct) for s in tot],
                                              [s.cluster for s in tot], resamples=resamples),
            }
        out[key] = table
    return out


# ── Reporting ───────────────────────────────────────────────────────────────

def _jsonable(o: Any) -> Any:
    if is_dataclass(o) and not isinstance(o, type):
        return _jsonable(asdict(o))
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, list | tuple):
        return [_jsonable(v) for v in o]
    if isinstance(o, float) and o != o:  # NaN is not valid JSON
        return None
    if isinstance(o, Path):
        return str(o)
    return o


def write_report(result: RunResult, info: dict, predictor: Predictor, reports_root: Path, **params: Any) -> Path:
    out = reports_root / result.run_id
    (out / "raw").mkdir(parents=True, exist_ok=True)
    config = {
        "run_id": result.run_id,
        "created_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "git": git_state(),
        "dataset": info,
        "predictor": predictor.describe(),
        "params": params,
        "environment": {"python": platform.python_version(), "platform": platform.platform(), "hardware": hardware()},
    }
    (out / "config.json").write_text(json.dumps(_jsonable(config), ensure_ascii=False, indent=2) + "\n",
                                     encoding="utf-8")
    (out / "metrics.json").write_text(json.dumps(_jsonable(result.summary), ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf-8")
    by_id = {s.id: s for s in result.scores}
    with (out / "raw" / "predictions.jsonl").open("w", encoding="utf-8") as fh:
        for p in result.predictions:
            row = _jsonable(asdict(p))
            if p.sample_id in by_id:
                row["fields"] = _jsonable(by_id[p.sample_id].fields)
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    (out / "summary.md").write_text(render_summary(result, config), encoding="utf-8")
    return out


def render_summary(r: RunResult, config: dict) -> str:
    s = r.summary
    ds = config["dataset"]
    source = f"`{ds.get('repo')}@{str(ds.get('revision'))[:12]}`" if ds.get("repo") else \
        f"generator v{ds.get('generator_version')}, seed {ds.get('seed')}"
    git = config["git"]
    lines = [
        f"# Run `{r.run_id}`",
        "",
        f"- **Predictor:** `{r.predictor}`",
        f"- **Dataset:** `{r.dataset}` ({source}), {s['samples']} samples",
        f"- **Code:** `{(git['commit'] or 'unknown')[:12]}`{' (uncommitted changes)' if git['dirty'] else ''}",
        f"- **Created:** {config['created_utc']}",
        "",
        "Values are percentages with 95 % bootstrap confidence intervals in brackets.",
        "",
    ]
    lat = s.get("latency_s", {})
    if r.task == "ocr_transcribe":
        lines += ["Transcripts only: this dataset has no printed text to score OCR against. They are kept in "
                  "`raw/predictions.jsonl` for the `cached` OCR engine."]
    elif r.task in ("ocr_line", "ocr_page"):
        if r.task == "ocr_line":
            unit, group, col = "Lines", "Script class", "CER, folded"
            note = "Folded ignores case, accents and repeated spaces."
        else:
            unit, group, col = "Receipts", "Severity", "CER, content"
            note = ("Whole receipts against the printed text; blank lines and spacing ignored. Content also folds "
                    "case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).")
        lines += ["## Character error rate (lower is better)", "",
                  f"Edits per 100 reference characters. {note}", "",
                  f"| {group} | {unit} | CER | {col} |", "|---|---:|---:|---:|"]
        for g, n in s["groups"].items():
            lines.append(f"| {g} | {n} | {s['cer'][g].fmt()} | {s['cer_folded'][g].fmt()} |")
        lines.append(f"| **all** | {s['samples']} | **{s['cer']['all'].fmt()}** | **{s['cer_folded']['all'].fmt()}** |")
    else:
        lines += [
            "## Headline", "", "| Metric | Value |", "|---|---:|",
            f"| Receipts with every critical field correct | {s['all_critical_correct'].fmt()} |",
            f"| Valid structured output | {s['valid_output'].fmt()} |",
            f"| Invented a value for a field not on the receipt | {s['hallucination_on_absent_fields'].fmt()} |",
            f"| Wrong values that appear nowhere on the receipt | {s['unsupported_wrong_values'].fmt()} |",
            "", "## Per field", "", "| Field | Accuracy | Score | n |", "|---|---:|---:|---:|",
        ]
        for name, f in s["fields"].items():
            lines.append(f"| `{name}` | {f['accuracy'].fmt()} | {f['score'].fmt()} | {f['accuracy'].n} |")
        cal = s.get("calibration")
        if cal:
            aa = cal["auto_approve"]
            lines += ["", "## Confidence", "",
                      f"Per-field confidence on the critical fields ({cal['receipts']} receipts). A receipt is "
                      f"auto-approved when every critical field reaches {cal['threshold']}.", "",
                      "| Metric | Value |", "|---|---:|",
                      f"| Separates right from wrong fields (AUROC, 0.5 = chance) | "
                      f"{_fmt_ratio(cal['field_auroc'])} |",
                      f"| The same, on values actually returned (missing fields excluded) | "
                      f"{_fmt_ratio(cal['returned_auroc'])} |",
                      f"| Receipts auto-approved (coverage) | {aa['coverage'].fmt()} |",
                      f"| Auto-approved receipts that are fully correct (precision) | {aa['precision'].fmt()} |",
                      f"| Wrong receipts approved anyway | {aa['missed_errors'].fmt()} |",
                      "", "| Threshold | Precision | Coverage | Wrong approved |", "|---:|---:|---:|---:|"]
            for t, row in cal["sweep"].items():
                lines.append(f"| {t} | {_pct(row['precision'])} | {_pct(row['coverage'])} | "
                             f"{_pct(row['missed_errors'])} |")
        for key, table in s.get("breakdowns", {}).items():
            lines += ["", f"## By {key.replace('_', ' ')}", "", f"| {key} | n | All critical correct | Total correct |",
                      "|---|---:|---:|---:|"]
            for g, row in table.items():
                lines.append(f"| {g} | {row['n']} | {row['all_critical_correct'].fmt()} | "
                             f"{row['total_accuracy'].fmt()} |")
    if lat:
        lines += ["", "## Speed", "", f"- Latency per sample: p50 {lat['p50']:.3f} s, p95 {lat['p95']:.3f} s",
                  f"- Throughput: {lat['throughput_per_s']:.2f} samples/s", f"- Errors: {s['errors']}"]
    return "\n".join(lines) + "\n"


def _pct(v: float) -> str:
    return "n/a" if v != v else f"{100 * v:.1f}"


def _fmt_ratio(e: m.Estimate) -> str:
    if e.n == 0 or e.value != e.value:
        return "n/a"
    return f"{e.value:.3f} [{e.low:.3f}, {e.high:.3f}]"
