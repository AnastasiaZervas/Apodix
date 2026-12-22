"""Per-field confidence from independent evidence.

Model self-reported confidence and token log-probabilities are poorly calibrated for
extraction: a model that confidently transcribes a misread digit gets high
log-probability for a wrong answer. Confidence here is built only from evidence the
model cannot influence:

* deterministic validation checks (ΑΦΜ checksum, VAT and total arithmetic, ...),
* an independent OCR transcript (does the extracted value actually appear on the page?),
* agreement with a second, differently-prompted extraction pass.

The weights are deliberately simple and explainable; they are tuned on the dev split
of the evaluation data, and the eval reports how well the score separates right from
wrong fields (AUROC, auto-approve precision and coverage).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date

from app.pipeline.normalize import find_amounts, fold
from app.pipeline.validate import ValidationReport, validate
from app.schemas import CRITICAL_FIELDS, ReceiptExtraction


@dataclass(frozen=True)
class Weights:
    present: float = 0.6
    check_passed: float = 0.3
    check_failed: float = -0.4
    ocr_found: float = 0.2
    ocr_missing: float = -0.3
    pass_agree: float = 0.2
    pass_disagree: float = -0.4
    approve_threshold: float = 0.75


DEFAULT_WEIGHTS = Weights()


@dataclass
class FieldConfidence:
    field: str
    score: float
    reasons: list[str] = field(default_factory=list)


@dataclass
class ConfidenceReport:
    fields: dict[str, FieldConfidence]
    needs_review: bool
    review_fields: list[str]


def _date_variants(d: date) -> list[str]:
    return [
        d.strftime("%d/%m/%Y"), d.strftime("%d-%m-%Y"), d.strftime("%d.%m.%Y"),
        d.strftime("%d/%m/%y"), d.strftime("%d-%m-%y"), d.strftime("%d.%m.%y"),
        d.isoformat(),
    ]


def appears_in_text(field_name: str, value: object, ocr_text: str) -> bool | None:
    """Whether `value` is visible in the OCR transcript. None when the field type is not checkable."""
    if value is None or not ocr_text:
        return None
    if field_name in ("total", "net_total", "vat_total"):
        return any(abs(a - float(value)) < 0.005 for a in find_amounts(ocr_text))  # type: ignore[arg-type]
    if field_name == "merchant_vat_id":
        # Per line, so digits from neighbouring lines cannot be glued into a false match.
        return any(str(value) in re.sub(r"\D", "", line) for line in ocr_text.splitlines())
    if field_name == "issue_date":
        compact = ocr_text.replace(" ", "")
        return any(v in compact for v in _date_variants(value))  # type: ignore[arg-type]
    if field_name == "merchant_name":
        tokens = [t for t in re.split(r"\W+", fold(str(value))) if len(t) >= 3]
        if not tokens:
            return None
        hay = fold(ocr_text)
        return sum(t in hay for t in tokens) / len(tokens) >= 0.5
    return None


def score_fields(
    extraction: ReceiptExtraction,
    report: ValidationReport,
    *,
    ocr_text: str | None = None,
    second_pass: dict[str, object] | None = None,
    weights: Weights = DEFAULT_WEIGHTS,
    fields: tuple[str, ...] = CRITICAL_FIELDS,
) -> ConfidenceReport:
    out: dict[str, FieldConfidence] = {}
    for name in fields:
        value = getattr(extraction, name)
        fc = FieldConfidence(name, 0.0)
        if value is None or value == []:
            fc.reasons.append("missing")
            out[name] = fc
            continue
        score = weights.present
        fc.reasons.append("present")

        # Passing checks are correlated evidence (one misread can't pass three sums by luck,
        # but three sums also don't make a value "more right"), so they count once.
        # Every failing check counts on its own.
        checks = report.for_field(name)
        failed = [c for c in checks if c.passed is False]
        for check in failed:
            score += weights.check_failed
            fc.reasons.append(f"{check.name} failed: {check.detail}")
        if checks and not failed:
            score += weights.check_passed
            fc.reasons.extend(f"{c.name} ok" for c in checks)

        if ocr_text is not None:
            seen = appears_in_text(name, value, ocr_text)
            if seen is True:
                score += weights.ocr_found
                fc.reasons.append("seen in OCR")
            elif seen is False:
                score += weights.ocr_missing
                fc.reasons.append("not found in OCR")

        if second_pass is not None and name in second_pass:
            other = second_pass[name]
            agree = (
                abs(float(other) - float(value)) < 0.005  # type: ignore[arg-type]
                if isinstance(value, float) and other is not None
                else fold(str(other)) == fold(str(value))
            )
            score += weights.pass_agree if agree else weights.pass_disagree
            fc.reasons.append("second pass agrees" if agree else f"second pass says {other!r}")

        fc.score = round(min(1.0, max(0.0, score)), 3)
        out[name] = fc

    review = [n for n, fc in out.items() if fc.score < weights.approve_threshold]
    return ConfidenceReport(fields=out, needs_review=bool(review), review_fields=review)


def assess(
    extraction: ReceiptExtraction,
    *,
    ocr_text: str | None = None,
    second_pass: dict[str, object] | None = None,
    today: date | None = None,
    check_date_range: bool = True,
    weights: Weights = DEFAULT_WEIGHTS,
) -> ConfidenceReport:
    """Validate an extraction and score its critical fields: the one call the API and the evaluation share."""
    report = validate(extraction, today=today, check_date_range=check_date_range)
    return score_fields(extraction, report, ocr_text=ocr_text, second_pass=second_pass, weights=weights)
