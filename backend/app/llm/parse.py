"""Turn a model's reply into a `ReceiptExtraction`, or say precisely why it cannot.

With guided decoding the reply is already schema-shaped JSON. Without it (models or
servers that do not support it, and NuExtract's own template format), small models
wrap JSON in prose or code fences and write numbers the Greek way. The repairs here
are few, mechanical and the same for every model; anything else is reported as an
invalid output and scored as one.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from pydantic import ValidationError

from app.pipeline.normalize import normalize_vat_id, parse_amount
from app.schemas import ReceiptExtraction

_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)
_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)
_DMY_RE = re.compile(r"^(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{2}|\d{4})$")
_TIME_RE = re.compile(r"^(\d{1,2})[:.](\d{2})(?::\d{2})?$")
VALID_TIME_RE = re.compile(r"([01]\d|2[0-3]):[0-5]\d")  # HH:MM that exists
# A myDATA ΜΑΡΚ is a long number: 15 digits on receipts today (4000…). A short one is something else the
# model picked up: a batch number, the last digits of a card. The range leaves room for longer ΜΑΡΚ later.
MARK_DIGITS = (12, 20)
MARK_RE = re.compile(rf"\d{{{MARK_DIGITS[0]},{MARK_DIGITS[1]}}}")

AMOUNT_KEYS = ("net_total", "vat_total", "total")


@dataclass
class Parsed:
    extraction: ReceiptExtraction | None
    error: str | None = None
    repairs: list[str] = field(default_factory=list)  # what had to be fixed; reported, not hidden


def _json_object(text: str) -> Any:
    text = _THINK_RE.sub("", text).strip()
    text = _FENCE_RE.sub("", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise
        return json.loads(text[start:end + 1])


def _amount(v: Any) -> Any:
    if isinstance(v, str):
        return parse_amount(v)
    return v


def _date(v: Any) -> Any:
    if not isinstance(v, str):
        return v
    v = v.strip()
    m = _DMY_RE.match(v)
    if m:
        d, mo, y = (int(x) for x in m.groups())
        y = y + 2000 if y < 100 else y
        try:
            return date(y, mo, d).isoformat()
        except ValueError:
            return None
    return v[:10] if len(v) > 10 and v[4] == "-" else v  # "2026-12-01T00:00:00" -> date part


def _time(v: Any) -> Any:
    if not isinstance(v, str):
        return v
    v = v.strip().rsplit("T", 1)[-1]  # "2026-12-18T18:42:00" -> "18:42:00"
    m = _TIME_RE.match(v)
    return f"{int(m.group(1)):02d}:{m.group(2)}" if m else v


def coerce(data: dict[str, Any], repairs: list[str]) -> dict[str, Any]:
    """Mechanical fixes that do not change meaning, and values that cannot exist dropped to null (a time of
    10:68, a ΜΑΡΚ of four digits). Every fix applied is recorded in `repairs`."""
    out = dict(data)
    known = set(ReceiptExtraction.model_fields)
    extra = sorted(set(out) - known)
    for k in extra:
        out.pop(k)
    if extra:
        repairs.append(f"dropped unknown keys {extra}")
    for k in ("items", "vat_breakdown"):
        if out.get(k) is None and k in out:
            out[k] = []
    for k in AMOUNT_KEYS:
        if isinstance(out.get(k), str):
            out[k] = _amount(out[k])
            repairs.append(f"{k} from text")
    for row in out.get("items") or []:
        if isinstance(row, dict):
            for k in ("quantity", "unit_price", "total"):
                if isinstance(row.get(k), str):
                    row[k] = _amount(row[k])
    for row in out.get("vat_breakdown") or []:
        if isinstance(row, dict):
            for k in ("rate", "net", "vat"):
                if isinstance(row.get(k), str):
                    row[k] = _amount(str(row[k]).replace("%", ""))
    if isinstance(out.get("merchant_vat_id"), str | int):
        raw = str(out["merchant_vat_id"])
        out["merchant_vat_id"] = normalize_vat_id(raw)
        if out["merchant_vat_id"] != raw:
            repairs.append("merchant_vat_id normalised")
    if isinstance(out.get("mydata_mark"), str | int):
        digits = re.sub(r"\D", "", str(out["mydata_mark"]))
        if digits and not MARK_RE.fullmatch(digits):
            repairs.append(f"dropped mydata_mark {digits!r}: a ΜΑΡΚ has {MARK_DIGITS[0]}-{MARK_DIGITS[1]} digits")
            digits = ""
        out["mydata_mark"] = digits or None
    if "issue_date" in out:
        out["issue_date"] = _date(out["issue_date"])
    if "issue_time" in out:
        out["issue_time"] = _time(out["issue_time"])
        if isinstance(out["issue_time"], str) and not VALID_TIME_RE.fullmatch(out["issue_time"]):
            repairs.append(f"dropped impossible issue_time {out['issue_time']!r}")
            out["issue_time"] = None
    for k in ("payment_method", "category"):
        if isinstance(out.get(k), str):
            out[k] = out[k].strip().lower() or None
    return out


LIST_KEYS = ("items", "vat_breakdown")
MAX_SALVAGE_ROUNDS = 5


def _drop_invalid(data: dict[str, Any], exc: ValidationError, repairs: list[str]) -> bool:
    """Null each top-level field the schema rejected (a list keeps its valid rows). False if nothing to drop."""
    rows: dict[str, set[int]] = {}
    fields: set[str] = set()
    for err in exc.errors():
        loc = err["loc"]
        if not loc or not isinstance(loc[0], str) or loc[0] not in data:
            continue
        if loc[0] in LIST_KEYS and len(loc) > 1 and isinstance(loc[1], int):
            rows.setdefault(loc[0], set()).add(loc[1])
        else:
            fields.add(loc[0])
    for k in sorted(fields):
        data[k] = [] if k in LIST_KEYS else None
        repairs.append(f"dropped invalid {k}")
    for k, bad in sorted(rows.items()):
        if k in fields or not isinstance(data.get(k), list):
            continue
        data[k] = [row for i, row in enumerate(data[k]) if i not in bad]
        repairs.append(f"dropped {len(bad)} invalid {k} row(s)")
    return bool(fields or rows)


def parse_extraction(text: str, *, salvage: bool = False) -> Parsed:
    """`salvage`: when some fields are invalid (a date with month 13), keep the receipt with those fields
    empty instead of rejecting all of it. An emptied critical field has no confidence, so the receipt goes
    to review; every dropped field is listed in `repairs`."""
    if not text.strip():
        return Parsed(None, "empty output")
    try:
        data = _json_object(text)
    except json.JSONDecodeError as exc:
        return Parsed(None, f"invalid JSON: {exc.msg} at char {exc.pos}")
    if not isinstance(data, dict):
        return Parsed(None, f"expected a JSON object, got {type(data).__name__}")
    repairs: list[str] = []
    data = coerce(data, repairs)
    for _ in range(MAX_SALVAGE_ROUNDS if salvage else 1):
        try:
            return Parsed(ReceiptExtraction.model_validate(data), None, repairs)
        except ValidationError as exc:
            last = exc
            if not salvage or not _drop_invalid(data, exc, repairs):
                break
    first = last.errors()[0]
    where = ".".join(str(p) for p in first["loc"])
    return Parsed(None, f"schema: {where}: {first['msg']} ({last.error_count()} errors)", repairs)
