"""Scoring: compare a prediction with the ground truth, field by field, with confidence intervals.

Conventions
-----------
* A field is scored for a sample only if the dataset scores it (INFO.json
  `scored_fields`) and the gold record contains the key. A key whose gold value
  is None means "not printed on this receipt": the correct answer is null, and
  any value is a hallucination.
* Every field gets a score in [0, 1] and a boolean `correct`:
    amounts          equal to the cent
    date/time/ids    equal after normalisation (ΑΦΜ digits, "9:05" -> "09:05", ...)
    merchant_name    ANLS similarity (accent/case-folded, < 0.5 counts as 0); correct if >= 0.9
    items, VAT lines F1 of one-to-one matched lines; correct only if F1 == 1
* Confidence intervals come from a bootstrap over samples. When samples are
  not independent (the four degradation levels of one synthetic receipt),
  whole clusters are resampled together, so the interval is not too narrow.
"""

from __future__ import annotations

import math
import random
import re
import unicodedata
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from app.pipeline.confidence import appears_in_text
from app.pipeline.normalize import fold, normalize_vat_id
from app.schemas import CRITICAL_FIELDS, ReceiptExtraction
from rapidfuzz.distance import Levenshtein

AMOUNT_FIELDS = ("total", "net_total", "vat_total")
EXACT_FIELDS = ("issue_date", "issue_time", "merchant_vat_id", "mydata_mark", "payment_method", "category")
TEXT_FIELDS = ("merchant_name",)
LIST_FIELDS = ("items", "vat_breakdown")
ANLS_THRESHOLD = 0.5
TEXT_CORRECT = 0.9
CENT = 0.005


# ── Normalisation ───────────────────────────────────────────────────────────

def _norm_text(s: Any) -> str:
    return re.sub(r"\s+", " ", fold(str(s))).strip()


def _norm_exact(name: str, v: Any) -> str | None:
    if v is None or v == "":
        return None
    if name == "merchant_vat_id":
        return normalize_vat_id(str(v)) or re.sub(r"\D", "", str(v))
    if name == "mydata_mark":
        return re.sub(r"\D", "", str(v)) or None
    if name == "issue_time":
        m = re.match(r"\s*(\d{1,2})[:.](\d{2})", str(v))
        return f"{int(m.group(1)):02d}:{m.group(2)}" if m else str(v).strip()
    if name == "issue_date":
        return v.isoformat() if isinstance(v, date) else str(v).strip()[:10]
    return str(v).strip().lower()


def _num(v: Any) -> float | None:
    try:
        return None if v is None else float(v)
    except (TypeError, ValueError):
        return None


def similarity(a: str, b: str) -> float:
    """Normalised Levenshtein similarity in [0, 1]."""
    if not a and not b:
        return 1.0
    return 1.0 - Levenshtein.distance(a, b) / max(len(a), len(b))


def anls(gold: str, pred: str) -> float:
    s = similarity(_norm_text(gold), _norm_text(pred))
    return s if s >= ANLS_THRESHOLD else 0.0


# ── Per-field comparison ────────────────────────────────────────────────────

@dataclass(frozen=True)
class FieldResult:
    score: float
    correct: bool
    absent_in_gold: bool = False  # the receipt does not show this field
    hallucinated: bool = False  # a value was returned for a field that is not on the receipt
    unsupported: bool | None = None  # wrong value that does not appear anywhere in the receipt text


def _match_lines(gold: list[dict], pred: list[dict], pair_score: Callable[[dict, dict], float]) -> float:
    """F1 of a greedy one-to-one matching; pairs scoring below 1 count as partial matches."""
    if not gold and not pred:
        return 1.0
    if not gold or not pred:
        return 0.0
    pairs = sorted(((pair_score(g, p), gi, pi) for gi, g in enumerate(gold) for pi, p in enumerate(pred)), reverse=True)
    used_g, used_p, tp = set(), set(), 0.0
    for s, gi, pi in pairs:
        if s <= 0 or gi in used_g or pi in used_p:
            continue
        used_g.add(gi)
        used_p.add(pi)
        tp += s
    precision, recall = tp / len(pred), tp / len(gold)
    return 0.0 if tp == 0 else 2 * precision * recall / (precision + recall)


def _item_pair(g: dict, p: dict) -> float:
    """An item matches when its line total is right; the name similarity scales the credit."""
    gt, pt = _num(g.get("total")), _num(p.get("total"))
    if gt is None or pt is None or abs(gt - pt) > CENT:
        return 0.0
    return anls(g.get("name", ""), p.get("name", "")) if g.get("name") else 1.0


def _vat_pair(g: dict, p: dict) -> float:
    if _num(g.get("rate")) != _num(p.get("rate")):
        return 0.0
    for key in ("net", "vat"):
        gv, pv = _num(g.get(key)), _num(p.get(key))
        if gv is not None and (pv is None or abs(gv - pv) > CENT):
            return 0.0
    return 1.0


def compare_field(name: str, gold: Any, pred: Any, receipt_text: str | None = None) -> FieldResult:
    if name in LIST_FIELDS:
        gold_list, pred_list = list(gold or []), list(pred or [])
        f1 = _match_lines(gold_list, pred_list, _item_pair if name == "items" else _vat_pair)
        return FieldResult(score=f1, correct=f1 >= 1.0 - 1e-9, absent_in_gold=not gold_list,
                           hallucinated=not gold_list and bool(pred_list))

    pred_empty = pred is None or pred == ""
    if gold is None:
        return FieldResult(score=float(pred_empty), correct=pred_empty, absent_in_gold=True,
                           hallucinated=not pred_empty)
    if pred_empty:
        return FieldResult(score=0.0, correct=False)

    if name in AMOUNT_FIELDS:
        g, p = _num(gold), _num(pred)
        ok = g is not None and p is not None and abs(g - p) <= CENT
        result = FieldResult(score=float(ok), correct=ok)
    elif name in TEXT_FIELDS:
        s = anls(str(gold), str(pred))
        result = FieldResult(score=s, correct=s >= TEXT_CORRECT)
    else:
        ok = _norm_exact(name, gold) == _norm_exact(name, pred)
        result = FieldResult(score=float(ok), correct=ok)

    if not result.correct and receipt_text:
        value: Any = pred
        if name == "issue_date" and isinstance(pred, str):
            try:
                value = date.fromisoformat(pred[:10])
            except ValueError:
                value = None
        seen = appears_in_text(name, value, receipt_text) if value is not None else None
        if seen is not None:
            result = FieldResult(result.score, result.correct, unsupported=not seen)
    return result


# ── Per-sample scoring ──────────────────────────────────────────────────────

@dataclass
class SampleScore:
    id: str
    cluster: str
    valid: bool  # the strategy returned a schema-valid extraction
    fields: dict[str, FieldResult] = field(default_factory=dict)
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def critical_scored(self) -> list[str]:
        return [f for f in CRITICAL_FIELDS if f in self.fields and not self.fields[f].absent_in_gold]

    @property
    def all_critical_correct(self) -> bool | None:
        crit = self.critical_scored
        return None if not crit else all(self.fields[f].correct for f in crit)


def as_dict(pred: ReceiptExtraction | dict | None) -> dict | None:
    if pred is None:
        return None
    if isinstance(pred, ReceiptExtraction):
        return pred.model_dump(mode="json")
    return ReceiptExtraction.model_validate(pred).model_dump(mode="json")


def score_sample(
    sample_id: str,
    gold: dict[str, Any],
    pred: ReceiptExtraction | dict | None,
    scored_fields: Iterable[str],
    *,
    cluster: str | None = None,
    receipt_text: str | None = None,
    meta: dict[str, Any] | None = None,
) -> SampleScore:
    """Score one prediction. `pred=None` means the strategy failed or returned invalid output."""
    try:
        p = as_dict(pred)
    except ValueError:
        p = None
    out = SampleScore(id=sample_id, cluster=cluster or sample_id, valid=p is not None, meta=meta or {})
    for name in scored_fields:
        if name not in gold:
            continue
        out.fields[name] = compare_field(name, gold[name], (p or {}).get(name), receipt_text)
    return out


# ── Aggregation with bootstrap confidence intervals ─────────────────────────

@dataclass(frozen=True)
class Estimate:
    value: float
    low: float
    high: float
    n: int

    def fmt(self, pct: bool = True) -> str:
        if self.n == 0 or math.isnan(self.value):
            return "n/a"
        k = 100 if pct else 1
        return f"{self.value * k:.1f} [{self.low * k:.1f}, {self.high * k:.1f}]"


def bootstrap(
    values: Sequence[float],
    clusters: Sequence[str] | None = None,
    *,
    resamples: int = 2000,
    seed: int = 0,
    confidence: float = 0.95,
) -> Estimate:
    """Mean with a percentile bootstrap interval, resampling whole clusters when given."""
    if not values:
        return Estimate(float("nan"), float("nan"), float("nan"), 0)
    groups: dict[str, list[float]] = {}
    for i, v in enumerate(values):
        groups.setdefault(clusters[i] if clusters else str(i), []).append(v)
    keys = list(groups)
    sums = {k: (sum(groups[k]), len(groups[k])) for k in keys}
    rng = random.Random(seed)
    means = []
    for _ in range(resamples):
        total = count = 0.0
        for k in rng.choices(keys, k=len(keys)):
            s, n = sums[k]
            total += s
            count += n
        means.append(total / count)
    means.sort()
    alpha = (1 - confidence) / 2
    lo = means[int(alpha * (resamples - 1))]
    hi = means[int((1 - alpha) * (resamples - 1))]
    return Estimate(sum(values) / len(values), lo, hi, len(values))


def paired_difference(
    a: dict[str, float], b: dict[str, float], clusters: dict[str, str] | None = None, **kw: Any
) -> Estimate:
    """Mean of (a - b) over the samples both systems were scored on, with a cluster bootstrap CI.
    If the interval excludes 0, the difference is unlikely to be chance."""
    ids = sorted(set(a) & set(b))
    diffs = [a[i] - b[i] for i in ids]
    return bootstrap(diffs, [clusters[i] for i in ids] if clusters else None, **kw)


def summarize(scores: Sequence[SampleScore], fields: Sequence[str], **kw: Any) -> dict[str, Any]:
    """Headline metrics with 95 % bootstrap intervals."""
    clusters = [s.cluster for s in scores]
    out: dict[str, Any] = {
        "samples": len(scores),
        "valid_output": bootstrap([float(s.valid) for s in scores], clusters, **kw),
    }
    crit = [(float(s.all_critical_correct), s.cluster) for s in scores if s.all_critical_correct is not None]
    out["all_critical_correct"] = bootstrap([v for v, _ in crit], [c for _, c in crit], **kw)

    per_field: dict[str, dict[str, Estimate]] = {}
    absent: list[tuple[float, str]] = []
    unsupported: list[tuple[float, str]] = []
    for name in fields:
        present = [
            (s.fields[name], s.cluster)
            for s in scores
            if name in s.fields and not s.fields[name].absent_in_gold
        ]
        if not present:
            continue
        per_field[name] = {
            "accuracy": bootstrap([float(r.correct) for r, _ in present], [c for _, c in present], **kw),
            "score": bootstrap([r.score for r, _ in present], [c for _, c in present], **kw),
        }
        for s in scores:
            r = s.fields.get(name)
            if r is None:
                continue
            if r.absent_in_gold:
                absent.append((float(r.hallucinated), s.cluster))
            elif r.unsupported is not None:
                unsupported.append((float(r.unsupported), s.cluster))
    out["fields"] = per_field
    out["hallucination_on_absent_fields"] = bootstrap([v for v, _ in absent], [c for _, c in absent], **kw)
    out["unsupported_wrong_values"] = bootstrap([v for v, _ in unsupported], [c for _, c in unsupported], **kw)
    return out


# ── Confidence: does it separate right from wrong? ──────────────────────────

APPROVE_THRESHOLD = 0.75  # app.pipeline.confidence.Weights.approve_threshold
THRESHOLD_SWEEP = (0.5, 0.6, 0.7, 0.75, 0.8, 0.9, 1.0)


def auroc(scores: Sequence[float], labels: Sequence[bool]) -> float:
    """Probability that a correct field scores higher than a wrong one (ties count half).
    0.5 = the confidence is no better than a coin, 1.0 = it separates them perfectly."""
    pos = [s for s, ok in zip(scores, labels, strict=True) if ok]
    neg = [s for s, ok in zip(scores, labels, strict=True) if not ok]
    if not pos or not neg:
        return float("nan")
    ranked = sorted(pos + neg)
    # Rank-sum (Mann-Whitney U) with average ranks for ties: O(n log n).
    ranks: dict[float, float] = {}
    i = 0
    while i < len(ranked):
        j = i
        while j < len(ranked) and ranked[j] == ranked[i]:
            j += 1
        ranks[ranked[i]] = (i + j + 1) / 2  # 1-based average rank
        i = j
    u = sum(ranks[s] for s in pos) - len(pos) * (len(pos) + 1) / 2
    return u / (len(pos) * len(neg))


def _bootstrap_stat(units: list[Any], stat: Callable[[list[Any]], float], *, resamples: int, seed: int = 0
                    ) -> tuple[float, float]:
    rng = random.Random(seed)
    values = sorted(v for v in (stat(rng.choices(units, k=len(units))) for _ in range(resamples)) if v == v)
    if not values:
        return float("nan"), float("nan")
    return values[int(0.025 * (len(values) - 1))], values[int(0.975 * (len(values) - 1))]


def calibration(
    scores: Sequence[SampleScore],
    confidence: dict[str, dict[str, float]],
    *,
    threshold: float = APPROVE_THRESHOLD,
    returned: dict[str, set[str]] | None = None,
    resamples: int = 2000,
) -> dict[str, Any] | None:
    """How useful the per-field confidence is, on the critical fields the receipt shows.

    field_auroc         confidence ranks correct fields above wrong ones
    returned_auroc      the same on values the system actually returned (`returned`: sample id ->
                        field names): a missing field is wrong and scores 0, which is easy to rank;
                        this asks the hard question, whether a returned value can be trusted
    auto_approve        a receipt is approved when every critical field reaches the threshold;
                        precision = approved receipts that are fully correct,
                        coverage  = receipts approved (the work saved),
                        missed    = wrong receipts that were approved anyway (the risk)
    sweep               the same at other thresholds (point estimates), to pick one on dev
    """
    rows = []  # (cluster, [(confidence, correct) per field], all_critical_correct)
    for s in scores:
        crit = s.critical_scored
        if not crit:
            continue
        conf = confidence.get(s.id) or {}
        given = (returned or {}).get(s.id, set(crit)) if returned is not None else set(crit)
        fields = [(float(conf.get(f, 0.0)), s.fields[f].correct, f in given) for f in crit]
        rows.append((s.cluster, fields, bool(s.all_critical_correct)))
    if not rows or not confidence:
        return None

    by_cluster: dict[str, list[Any]] = {}
    for r in rows:
        by_cluster.setdefault(r[0], []).append(r)
    units = list(by_cluster.values())

    def flat(us: list[Any]) -> list[Any]:
        return [r for u in us for r in u]

    def field_auc(us: list[Any], only_returned: bool = False) -> float:
        triples = [f for r in flat(us) for f in r[1] if f[2] or not only_returned]
        return auroc([c for c, _, _ in triples], [ok for _, ok, _ in triples])

    def approve(us: list[Any], t: float) -> tuple[float, float, float]:
        rs = flat(us)
        approved = [r for r in rs if all(c >= t for c, _, _ in r[1])]
        wrong = [r for r in rs if not r[2]]
        precision = sum(r[2] for r in approved) / len(approved) if approved else float("nan")
        coverage = len(approved) / len(rs) if rs else float("nan")
        missed = sum(1 for r in wrong if all(c >= t for c, _, _ in r[1])) / len(wrong) if wrong else float("nan")
        return precision, coverage, missed

    def est(stat: Callable[[list[Any]], float], n: int) -> Estimate:
        lo, hi = _bootstrap_stat(units, stat, resamples=resamples)
        return Estimate(stat(units), lo, hi, n)

    n_fields = sum(len(r[1]) for r in rows)
    return {
        "threshold": threshold,
        "receipts": len(rows),
        "field_auroc": est(field_auc, n_fields),
        "returned_auroc": est(lambda us: field_auc(us, only_returned=True), sum(f[2] for r in rows for f in r[1])),
        "auto_approve": {
            "precision": est(lambda us: approve(us, threshold)[0], len(rows)),
            "coverage": est(lambda us: approve(us, threshold)[1], len(rows)),
            "missed_errors": est(lambda us: approve(us, threshold)[2], sum(1 for r in rows if not r[2])),
        },
        "sweep": {str(t): dict(zip(("precision", "coverage", "missed_errors"), approve(units, t), strict=True))
                  for t in THRESHOLD_SWEEP},
    }


# ── OCR: character error rate ───────────────────────────────────────────────

def normalize_page(text: str) -> str:
    """Page transcript for CER: blank lines dropped, runs of spaces collapsed, line breaks kept.
    Spacing inside a receipt line is layout, not reading, so it is not counted as an error."""
    lines = (" ".join(line.split()) for line in (text or "").splitlines())
    return "\n".join(line for line in lines if line)


# Greek capitals that are drawn exactly like a Latin capital in receipt fonts.
_LOOKALIKE = str.maketrans("ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ", "ABEZHIKMNOPTYX")
_RULER_RE = re.compile(r"^[\W_]+$")


def content_page(text: str) -> str:
    """Page transcript reduced to its content: case, accents and look-alike Greek/Latin capitals
    folded (no OCR can tell Α from A in a monospace font), ruler lines (=====) dropped."""
    lines = (_norm_text(line).translate(_LOOKALIKE) for line in normalize_page(text).splitlines())
    return "\n".join(line for line in lines if line and not _RULER_RE.match(line))


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def cer_counts(gold: str, pred: str, folded: bool = False) -> tuple[int, int]:
    """(edit distance, reference length). Folded ignores case, accents and repeated spaces."""
    g, p = _nfc(gold), _nfc(pred or "")
    if folded:
        g, p = _norm_text(g), _norm_text(p)
    return Levenshtein.distance(g, p), len(g)


def corpus_cer(pairs: Sequence[tuple[str, str]], folded: bool = False) -> float:
    """Micro-averaged CER: total edits / total reference characters (long lines weigh more)."""
    edits = chars = 0
    for gold, pred in pairs:
        e, n = cer_counts(gold, pred, folded)
        edits += e
        chars += n
    return edits / chars if chars else float("nan")


def cer_by_group(rows: Sequence[tuple[str, str, str]], folded: bool = False) -> dict[str, float]:
    """rows = (group, gold, pred) -> CER per group, plus 'all'."""
    groups: dict[str, list[tuple[str, str]]] = {}
    for g, gold, pred in rows:
        groups.setdefault(g, []).append((gold, pred))
    out = {g: corpus_cer(pairs, folded) for g, pairs in sorted(groups.items())}
    out["all"] = corpus_cer([(gold, pred) for _, gold, pred in rows], folded)
    return out


def cer_estimate(
    pairs: Sequence[tuple[str, str]], folded: bool = False, *, clusters: Sequence[str] | None = None,
    resamples: int = 2000, seed: int = 0
) -> Estimate:
    """Corpus CER with a bootstrap interval (ratio of summed edits to summed characters).

    Resamples lines, or whole clusters when given (the degradation levels of one receipt)."""
    counts = [cer_counts(g, p, folded) for g, p in pairs]
    total_chars = sum(n for _, n in counts)
    if not counts or total_chars == 0:
        return Estimate(float("nan"), float("nan"), float("nan"), 0)
    groups: dict[str, list[tuple[int, int]]] = {}
    for i, c in enumerate(counts):
        groups.setdefault(clusters[i] if clusters else str(i), []).append(c)
    units = [(sum(e for e, _ in g), sum(n for _, n in g)) for g in groups.values()]
    rng = random.Random(seed)
    ratios = []
    for _ in range(resamples):
        draw = rng.choices(units, k=len(units))
        chars = sum(n for _, n in draw)
        ratios.append(sum(e for e, _ in draw) / chars if chars else 0.0)
    ratios.sort()
    return Estimate(sum(e for e, _ in counts) / total_chars, ratios[int(0.025 * (resamples - 1))],
                    ratios[int(0.975 * (resamples - 1))], len(counts))
