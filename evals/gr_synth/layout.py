"""How a receipt's content is printed: lines of monospace text, as a fiscal register does it.

Three item styles seen on real Greek receipts, two paper widths (58 mm ≈ 32
characters, 80 mm ≈ 42), several date and ΑΦΜ notations, and distractor
numbers (phone, register id, receipt number, card digits, cash change) that a
reader must not confuse with the fields it is asked for.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from evals.gr_synth.content import Line, ReceiptContent

STYLES = ("classic", "columns", "twoline")
DATE_FORMATS = ("%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d.%m.%Y")
VAT_CODES = {6: "Α", 13: "Β", 24: "Γ", 4: "Α", 9: "Β", 17: "Γ"}
BIG_SCALE = 1.4  # double-height total line: same text, bigger font


@dataclass(frozen=True)
class PrintedLine:
    text: str
    align: str = "left"  # left | center
    bold: bool = False
    big: bool = False
    qr: str | None = None  # payload, for the QR code "line"


@dataclass
class Layout:
    width: int
    style: str
    date_format: str
    lines: list[PrintedLine] = field(default_factory=list)
    printed: dict[str, bool] = field(default_factory=dict)

    @property
    def text(self) -> str:
        """The receipt's printed text, as a perfect OCR would return it."""
        return "\n".join(line.text for line in self.lines if line.qr is None)


def money(x: float) -> str:
    """Greek notation: 1234.5 -> '1.234,50'."""
    s = f"{abs(x):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"-{s}" if x < 0 else s


def qty_text(line: Line) -> str:
    if line.by_weight:
        return f"{line.quantity:.3f}".replace(".", ",") + " KG"
    if line.quantity == int(line.quantity):
        return str(int(line.quantity))
    return f"{line.quantity:.2f}".replace(".", ",")


def unit_text(line: Line) -> str:
    assert line.unit_price is not None
    decimals = 3 if round(line.unit_price, 2) != line.unit_price else 2
    return f"{line.unit_price:.{decimals}f}".replace(".", ",")


def justify(left: str, right: str, width: int) -> str:
    gap = max(1, width - len(left) - len(right))
    return f"{left}{' ' * gap}{right}"


def _wrap_center(text: str, width: int) -> list[str]:
    words, out, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + ([cur] if cur else [])


def build_layout(c: ReceiptContent, rng: random.Random) -> Layout:
    """Lay the receipt out. Item names that do not fit are truncated in `c` itself,
    so the ground truth built afterwards matches what is printed."""
    width = rng.choice([32, 42])
    style = rng.choice(STYLES)
    lay = Layout(width=width, style=style, date_format=rng.choice(DATE_FORMATS))
    add = lay.lines.append
    m = c.merchant
    sep = rng.choice(["-", "="]) * width

    # Header
    for part in _wrap_center(m.name, width):
        add(PrintedLine(part, "center", bold=True))
    for text in (m.legal_name, m.activity, m.street, f"{m.postcode} {m.city}", f"ΤΗΛ: {m.phone}"):
        for part in _wrap_center(text, width):
            add(PrintedLine(part, "center"))
    afm = rng.choice([f"ΑΦΜ: {m.afm}", f"Α.Φ.Μ. {m.afm}", f"ΑΦΜ EL{m.afm}"])
    doy = f"ΔΟΥ: {m.doy}"
    if len(afm) + 2 + len(doy) <= width:
        add(PrintedLine(f"{afm}  {doy}", "center"))
    else:
        add(PrintedLine(afm, "center"))
        add(PrintedLine(doy, "center"))
    add(PrintedLine(""))
    add(PrintedLine("ΑΠΟΔΕΙΞΗ ΛΙΑΝΙΚΗΣ ΠΩΛΗΣΗΣ", "center", bold=True))
    when = c.issue_date.strftime(lay.date_format) + (f" {c.issue_time}" if c.show_time else "")
    add(PrintedLine(justify(f"ΑΡ. {c.receipt_no:06d}", when, width)))
    add(PrintedLine(sep))

    # Items
    max_name = width - 12
    always_qty = style in ("columns", "twoline")
    lay.printed["item_quantities"] = always_qty
    if style == "columns":
        add(PrintedLine(justify("ΠΕΡΙΓΡΑΦΗ", "ΠΟΣ.    ΤΙΜΗ     ΑΞΙΑ  ", width)))
    for line in c.lines:
        if len(line.name) > max_name:
            line.name = line.name[:max_name].rstrip()
        code = VAT_CODES[line.rate]
        if line.is_discount:
            add(PrintedLine(justify(line.name, f"{money(line.total)} {code}", width)))
            continue
        show_qty = always_qty or line.by_weight or line.quantity != 1
        if style == "classic":
            if show_qty:
                add(PrintedLine(f"  {qty_text(line)} X {unit_text(line)}"))
            add(PrintedLine(justify(line.name, f"{money(line.total)} {code}", width)))
        elif style == "columns":
            add(PrintedLine(line.name))
            cols = f"{qty_text(line):>8} {unit_text(line):>7} {money(line.total):>8} {code}"
            add(PrintedLine(justify("", cols, width)))
        else:  # twoline
            add(PrintedLine(justify(line.name, f"ΦΠΑ {line.rate}%", width)))
            add(PrintedLine(justify(f"  {qty_text(line)} X {unit_text(line)}", money(line.total), width)))
    add(PrintedLine(sep))

    # Total and payment
    big_width = int(width / BIG_SCALE)
    label = rng.choice(["ΣΥΝΟΛΟ", "ΠΛΗΡΩΤΕΟ", "ΣΥΝΟΛΟ ΕΥΡΩ"])
    add(PrintedLine(justify(label, money(c.total), big_width), bold=True, big=True))
    if c.cash_given is not None:
        add(PrintedLine(justify("ΜΕΤΡΗΤΑ", money(c.cash_given), width)))
        add(PrintedLine(justify("ΡΕΣΤΑ", money(round(c.cash_given - c.total, 2)), width)))
    else:
        add(PrintedLine(justify(rng.choice(["ΚΑΡΤΑ", "ΧΡΕΩΣΤΙΚΗ ΚΑΡΤΑ", "POS"]), money(c.total), width)))
        add(PrintedLine(f"{rng.choice(['VISA', 'MASTERCARD'])} ************{c.card_last4}"))
    add(PrintedLine(""))

    # VAT analysis
    add(PrintedLine("ΑΝΑΛΥΣΗ ΦΠΑ", "center"))
    add(PrintedLine(justify("ΦΠΑ%", "ΚΑΘΑΡΗ      ΦΠΑ   ΣΥΝΟΛΟ", width)))
    for v in c.vat:
        rate = int(v.rate)
        gross = round((v.net or 0) + (v.vat or 0), 2)
        add(PrintedLine(justify(f"{VAT_CODES[rate]} {rate}%", f"{money(v.net or 0):>8} {money(v.vat or 0):>7} "
                                                             f"{money(gross):>8}", width)))
    add(PrintedLine(sep))

    # Fiscal footer
    add(PrintedLine(f"ΑΡ.ΜΗΤΡ.ΦΗΜ: {c.register_id}"))
    if c.mark is not None:
        add(PrintedLine(f"ΜΑΡΚ: {c.mark}"))
        add(PrintedLine("", qr=f"MARK={c.mark};AFM={m.afm};TOTAL={c.total:.2f};DATE={c.issue_date.isoformat()}"))
    add(PrintedLine(rng.choice(["ΕΥΧΑΡΙΣΤΟΥΜΕ ΠΟΛΥ", "ΚΑΛΗ ΣΑΣ ΗΜΕΡΑ", "ΣΑΣ ΕΥΧΑΡΙΣΤΟΥΜΕ"]), "center"))
    return lay
