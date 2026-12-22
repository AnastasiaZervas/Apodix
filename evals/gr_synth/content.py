"""What a synthetic Greek receipt says: merchant, ΑΦΜ, items, VAT, payment.

Everything is drawn from a `random.Random` passed in by the caller, so the same
seed always produces the same receipt. Prices are VAT-inclusive, as on every
Greek retail receipt; the VAT analysis is derived per rate exactly the way a
fiscal cash register does it (net = gross / (1 + rate), VAT = gross - net), so
every generated receipt passes the validators in `app.pipeline.validate`.

Merchant names are invented; no real business is depicted.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import date, timedelta

from app.schemas import Category, LineItem, PaymentMethod, ReceiptExtraction, VatLine

# ── Merchants (fictional) ──────────────────────────────────────────────────

SURNAMES = [
    "ΠΑΠΑΔΟΠΟΥΛΟΣ", "ΚΑΛΟΓΕΡΟΠΟΥΛΟΣ", "ΝΙΚΟΛΑΙΔΗΣ", "ΓΕΩΡΓΙΟΥ", "ΜΑΥΡΙΔΗΣ", "ΚΩΝΣΤΑΝΤΙΝΙΔΗΣ",
    "ΑΛΕΞΙΟΥ", "ΣΤΑΥΡΟΠΟΥΛΟΣ", "ΧΑΤΖΗΔΑΚΗΣ", "ΜΠΟΥΡΑΣ", "ΔΗΜΗΤΡΙΑΔΗΣ", "ΤΣΑΚΙΡΗΣ", "ΒΛΑΧΟΣ",
    "ΚΑΡΑΓΙΑΝΝΗΣ", "ΠΕΤΡΙΔΗΣ", "ΛΑΜΠΡΟΥ", "ΣΑΡΡΗΣ", "ΖΑΦΕΙΡΙΟΥ",
]
FIRST_NAMES = ["ΓΕΩΡΓΙΟΣ", "ΜΑΡΙΑ", "ΙΩΑΝΝΗΣ", "ΕΛΕΝΗ", "ΔΗΜΗΤΡΙΟΣ", "ΑΙΚΑΤΕΡΙΝΗ", "ΝΙΚΟΛΑΟΣ", "ΣΟΦΙΑ"]
WORDS = ["ΑΝΑΤΟΛΗ", "ΑΙΓΑΙΟ", "ΟΛΥΜΠΟΣ", "ΑΣΤΕΡΙ", "ΠΛΑΤΑΝΟΣ", "ΓΩΝΙΑ", "ΛΙΜΑΝΙ", "ΑΜΥΓΔΑΛΙΑ", "ΚΥΜΑ",
         "ΦΑΡΟΣ", "ΑΡΜΟΝΙΑ", "ΔΡΟΣΙΑ"]
LEGAL_FORMS = ["Α.Ε.", "Ο.Ε.", "Ε.Ε.", "ΜΟΝ. Ι.Κ.Ε.", "Ι.Κ.Ε."]

CITIES = [
    ("ΑΘΗΝΑ", "104", "Α' ΑΘΗΝΩΝ"), ("ΘΕΣΣΑΛΟΝΙΚΗ", "546", "Δ' ΘΕΣΣΑΛΟΝΙΚΗΣ"), ("ΠΕΙΡΑΙΑΣ", "185", "Α' ΠΕΙΡΑΙΑ"),
    ("ΠΑΤΡΑ", "262", "Α' ΠΑΤΡΩΝ"), ("ΗΡΑΚΛΕΙΟ", "712", "ΗΡΑΚΛΕΙΟΥ"), ("ΛΑΡΙΣΑ", "412", "ΛΑΡΙΣΑΣ"),
    ("ΒΟΛΟΣ", "382", "ΒΟΛΟΥ"), ("ΙΩΑΝΝΙΝΑ", "452", "ΙΩΑΝΝΙΝΩΝ"), ("ΚΑΛΑΜΑΤΑ", "241", "ΚΑΛΑΜΑΤΑΣ"),
    ("ΜΑΡΟΥΣΙ", "151", "ΑΜΑΡΟΥΣΙΟΥ"),
]
# Islands where the reduced VAT rates (17/9/4 %) apply.
ISLAND_CITIES = [("ΛΕΡΟΣ", "854", "ΚΩ"), ("ΧΙΟΣ", "821", "ΧΙΟΥ"), ("ΣΑΜΟΣ", "831", "ΣΑΜΟΥ"),
                 ("ΜΥΤΙΛΗΝΗ", "811", "ΜΥΤΙΛΗΝΗΣ"), ("ΚΩΣ", "853", "ΚΩ")]
STREETS = ["ΕΡΜΟΥ", "ΤΣΙΜΙΣΚΗ", "ΑΓ. ΔΗΜΗΤΡΙΟΥ", "ΚΟΡΑΗ", "ΒΕΝΙΖΕΛΟΥ", "ΠΑΝΕΠΙΣΤΗΜΙΟΥ", "ΚΑΡΑΪΣΚΑΚΗ",
           "ΜΗΤΡΟΠΟΛΕΩΣ", "28ΗΣ ΟΚΤΩΒΡΙΟΥ", "ΑΡΙΣΤΟΤΕΛΟΥΣ", "ΕΘΝ. ΑΝΤΙΣΤΑΣΕΩΣ"]

ISLAND_RATES = {24: 17, 13: 9, 6: 4}

# ── Products per category: (name, VAT rate, min price, max price, sold by weight) ──

PRODUCTS: dict[Category, list[tuple[str, int, float, float, bool]]] = {
    Category.SUPERMARKET: [
        ("ΓΑΛΑ ΦΡΕΣΚΟ 1LT", 13, 1.15, 2.10, False), ("ΨΩΜΙ ΤΟΣΤ ΟΛΙΚΗΣ", 13, 1.40, 2.60, False),
        ("ΦΕΤΑ ΠΟΠ 400ΓΡ", 13, 3.90, 7.20, False), ("ΜΑΚΑΡΟΝΙΑ Ν.10 500ΓΡ", 13, 0.85, 1.90, False),
        ("ΕΛΑΙΟΛΑΔΟ ΕΞ.ΠΑΡΘ. 1LT", 13, 7.90, 13.90, False), ("ΓΙΑΟΥΡΤΙ ΣΤΡΑΓΓΙΣΤΟ 1KG", 13, 3.20, 5.40, False),
        ("ΝΤΟΜΑΤΕΣ ΕΓΧΩΡΙΕΣ", 13, 1.40, 3.20, True), ("ΜΠΑΝΑΝΕΣ", 13, 1.20, 2.10, True),
        ("ΚΟΤΟΠΟΥΛΟ ΦΙΛΕΤΟ", 13, 7.50, 11.90, True), ("ΖΑΧΑΡΗ ΛΕΥΚΗ 1KG", 13, 0.95, 1.60, False),
        ("ΝΕΡΟ ΦΥΣΙΚΟ 1.5LT", 13, 0.28, 0.65, False), ("ΚΑΦΕΣ ΕΛΛΗΝΙΚΟΣ 194ΓΡ", 24, 2.60, 4.30, False),
        ("ΜΠΥΡΑ ΚΟΥΤΙ 330ML", 24, 0.85, 1.60, False), ("ΑΠΟΡΡΥΠΑΝΤΙΚΟ ΠΙΑΤΩΝ", 24, 1.40, 3.40, False),
        ("ΧΑΡΤΙ ΚΟΥΖΙΝΑΣ 2ΤΕΜ", 24, 1.90, 3.90, False), ("ΣΑΜΠΟΥΑΝ 400ML", 24, 2.50, 6.20, False),
        ("ΣΑΚΟΥΛΑ ΜΕΤΑΦΟΡΑΣ", 24, 0.09, 0.15, False),
    ],
    Category.PHARMACY: [
        ("ΠΑΡΑΚΕΤΑΜΟΛΗ 500MG 20ΤΑΒ", 6, 1.80, 3.90, False), ("ΙΒΟΥΠΡΟΦΑΙΝΗ 400MG 20ΤΑΒ", 6, 2.40, 4.80, False),
        ("ΣΙΡΟΠΙ ΓΙΑ ΤΟ ΒΗΧΑ", 6, 5.50, 9.80, False), ("ΑΝΤΙΣΗΠΤΙΚΟ ΔΙΑΛΥΜΑ", 6, 2.20, 5.10, False),
        ("ΓΑΖΕΣ ΑΠΟΣΤΕΙΡΩΜΕΝΕΣ", 6, 1.50, 3.20, False), ("ΒΙΤΑΜΙΝΗ C 1000MG", 24, 6.90, 14.50, False),
        ("ΑΝΤΗΛΙΑΚΗ ΚΡΕΜΑ SPF50", 24, 11.90, 24.90, False), ("ΟΔΟΝΤΟΚΡΕΜΑ 75ML", 24, 2.90, 6.40, False),
        ("ΘΕΡΜΟΜΕΤΡΟ ΨΗΦΙΑΚΟ", 24, 6.50, 15.90, False), ("ΕΝΥΔΑΤΙΚΗ ΚΡΕΜΑ 50ML", 24, 9.80, 22.40, False),
    ],
    Category.FUEL: [
        ("ΑΜΟΛΥΒΔΗ 95", 24, 1.689, 1.959, False), ("ΑΜΟΛΥΒΔΗ 100", 24, 1.859, 2.149, False),
        ("DIESEL ΚΙΝΗΣΗΣ", 24, 1.469, 1.749, False),
    ],
    Category.RESTAURANT_CAFE: [
        ("ΦΡΕΝΤΟ ΕΣΠΡΕΣΣΟ", 13, 2.20, 4.20, False), ("ΦΡΑΠΕ", 13, 2.00, 3.60, False),
        ("ΚΑΠΟΥΤΣΙΝΟ", 13, 2.40, 4.50, False), ("ΤΟΣΤ ΖΑΜΠΟΝ ΤΥΡΙ", 13, 2.50, 4.80, False),
        ("ΧΥΜΟΣ ΠΟΡΤΟΚΑΛΙ ΦΥΣ.", 13, 3.00, 5.50, False), ("ΣΟΥΒΛΑΚΙ ΧΟΙΡΙΝΟ", 13, 2.80, 4.20, False),
        ("ΧΩΡΙΑΤΙΚΗ ΣΑΛΑΤΑ", 13, 6.50, 10.50, False), ("ΠΑΤΑΤΕΣ ΤΗΓΑΝΗΤΕΣ", 13, 3.00, 5.00, False),
        ("ΜΠΥΡΑ ΒΑΡΕΛΙ 500ML", 24, 4.00, 6.50, False), ("ΚΡΑΣΙ ΧΥΜΑ 500ML", 24, 5.00, 9.00, False),
        ("ΝΕΡΟ ΕΜΦΙΑΛ. 1LT", 13, 0.80, 1.50, False),
    ],
    Category.CLOTHING: [
        ("ΜΠΛΟΥΖΑ ΒΑΜΒΑΚΕΡΗ", 24, 8.90, 29.90, False), ("ΠΑΝΤΕΛΟΝΙ ΤΖΙΝ", 24, 19.90, 59.90, False),
        ("ΚΑΛΤΣΕΣ 3 ΖΕΥΓΗ", 24, 3.90, 8.90, False), ("ΖΑΚΕΤΑ ΠΛΕΚΤΗ", 24, 24.90, 69.90, False),
        ("ΦΟΥΣΤΑ ΜΙΝΙ", 24, 14.90, 39.90, False),
    ],
    Category.ELECTRONICS: [
        ("ΚΑΛΩΔΙΟ USB-C 1M", 24, 4.90, 14.90, False), ("ΦΟΡΤΙΣΤΗΣ ΤΟΙΧΟΥ 20W", 24, 9.90, 24.90, False),
        ("ΜΠΑΤΑΡΙΕΣ ΑΑ 4ΤΕΜ", 24, 2.90, 6.90, False), ("ΑΚΟΥΣΤΙΚΑ ΨΕΙΡΕΣ", 24, 14.90, 59.90, False),
        ("ΚΑΡΤΑ ΜΝΗΜΗΣ 64GB", 24, 7.90, 19.90, False), ("ΠΟΛΥΜΠΡΙΖΟ 4 ΘΕΣΕΩΝ", 24, 6.90, 16.90, False),
    ],
}

MERCHANT_TEMPLATES: dict[Category, list[str]] = {
    Category.SUPERMARKET: ["ΜΑΡΚΕΤ {word}", "ΥΠΕΡΑΓΟΡΑ {surname}", "MINI MARKET {word}", "ΠΑΝΤΟΠΩΛΕΙΟ {word}"],
    Category.PHARMACY: ["ΦΑΡΜΑΚΕΙΟ {surname}", "ΦΑΡΜΑΚΕΙΟ {word}"],
    Category.FUEL: ["ΠΡΑΤΗΡΙΟ ΚΑΥΣΙΜΩΝ {surname}", "ΚΑΥΣΙΜΑ {word}"],
    Category.RESTAURANT_CAFE: ["ΚΑΦΕ {word}", "ΤΑΒΕΡΝΑ {word}", "ΨΗΤΟΠΩΛΕΙΟ {surname}", "CAFE BAR {word}"],
    Category.CLOTHING: ["ΕΝΔΥΜΑΤΑ {surname}", "{word} FASHION"],
    Category.ELECTRONICS: ["ΗΛΕΚΤΡΟΝΙΚΑ {word}", "{word} ELECTRONICS"],
}
ACTIVITY = {
    Category.SUPERMARKET: "ΛΙΑΝΙΚΟ ΕΜΠΟΡΙΟ ΤΡΟΦΙΜΩΝ", Category.PHARMACY: "ΦΑΡΜΑΚΕΙΟ",
    Category.FUEL: "ΛΙΑΝ. ΕΜΠΟΡΙΟ ΚΑΥΣΙΜΩΝ", Category.RESTAURANT_CAFE: "ΥΠΗΡΕΣΙΕΣ ΕΣΤΙΑΣΗΣ",
    Category.CLOTHING: "ΛΙΑΝ. ΕΜΠΟΡΙΟ ΕΝΔΥΜΑΤΩΝ", Category.ELECTRONICS: "ΛΙΑΝ. ΕΜΠΟΡΙΟ ΗΛΕΚΤΡ. ΕΙΔΩΝ",
}
CATEGORY_WEIGHTS = {
    Category.SUPERMARKET: 0.35, Category.RESTAURANT_CAFE: 0.20, Category.PHARMACY: 0.15,
    Category.FUEL: 0.15, Category.CLOTHING: 0.08, Category.ELECTRONICS: 0.07,
}
ITEM_COUNT = {
    Category.SUPERMARKET: (3, 14), Category.PHARMACY: (1, 5), Category.FUEL: (1, 1),
    Category.RESTAURANT_CAFE: (1, 6), Category.CLOTHING: (1, 4), Category.ELECTRONICS: (1, 3),
}


@dataclass
class Merchant:
    name: str
    legal_name: str
    activity: str
    street: str
    postcode: str
    city: str
    doy: str  # tax office
    afm: str
    phone: str
    island: bool


@dataclass
class Line:
    """One sold line, with everything a layout may choose to print."""

    name: str
    total: float
    rate: int
    quantity: float = 1.0
    unit_price: float | None = None
    by_weight: bool = False
    is_discount: bool = False


@dataclass
class ReceiptContent:
    merchant: Merchant
    category: Category
    issue_date: date
    issue_time: str
    receipt_no: int
    register_id: str
    lines: list[Line]
    payment: PaymentMethod
    cash_given: float | None
    card_last4: str | None
    mark: str | None
    show_time: bool = True
    vat: list[VatLine] = field(default_factory=list)

    @property
    def total(self) -> float:
        return round(sum(line.total for line in self.lines), 2)


def make_afm(rng: random.Random) -> str:
    """A 9-digit ΑΦΜ with a valid check digit."""
    while True:
        digits = [rng.randint(0, 9) for _ in range(8)]
        if digits[0] == 0 and digits[1] == 0:
            continue
        check = (sum(d * 2 ** (8 - i) for i, d in enumerate(digits)) % 11) % 10
        return "".join(map(str, digits)) + str(check)


def _merchant(rng: random.Random, category: Category, island: bool) -> Merchant:
    template = rng.choice(MERCHANT_TEMPLATES[category])
    surname, word = rng.choice(SURNAMES), rng.choice(WORDS)
    name = template.format(surname=surname, word=word)
    if rng.random() < 0.5:
        legal = f"{surname} {rng.choice(FIRST_NAMES)}"
    else:
        legal = f"{word} {rng.choice(LEGAL_FORMS)}"
    city, prefix, doy = rng.choice(ISLAND_CITIES if island else CITIES)
    return Merchant(
        name=name,
        legal_name=legal,
        activity=ACTIVITY[category],
        street=f"{rng.choice(STREETS)} {rng.randint(1, 180)}",
        postcode=f"{prefix}{rng.randint(10, 99)}",
        city=city,
        doy=doy,
        afm=make_afm(rng),
        phone=f"2{rng.randint(100, 999)} {rng.randint(100000, 999999)}",
        island=island,
    )


def _price(rng: random.Random, lo: float, hi: float, decimals: int = 2) -> float:
    return round(rng.uniform(lo, hi), decimals)


def _lines(rng: random.Random, category: Category, island: bool) -> list[Line]:
    catalogue = PRODUCTS[category]
    rate_of = (lambda r: ISLAND_RATES[r]) if island else (lambda r: r)

    if category is Category.FUEL:
        name, rate, lo, hi, _ = rng.choice(catalogue)
        unit = _price(rng, lo, hi, 3)
        if rng.random() < 0.6:  # "fill for 20 €": the amount is round, litres follow
            total = float(rng.choice([10, 15, 20, 25, 30, 40, 50, 60]))
            litres = round(total / unit, 2)
        else:
            litres = round(rng.uniform(8, 55), 2)
            total = round(litres * unit, 2)
        return [Line(name=name, total=total, rate=rate_of(rate), quantity=litres, unit_price=unit)]

    lo_n, hi_n = ITEM_COUNT[category]
    count = rng.randint(lo_n, hi_n)
    picked = rng.sample(catalogue, k=min(count, len(catalogue)))
    lines: list[Line] = []
    for name, rate, lo, hi, by_weight in picked:
        unit = _price(rng, lo, hi)
        if by_weight:
            qty = round(rng.uniform(0.25, 2.4), 3)
        else:
            qty = float(rng.choices([1, 2, 3, 4], weights=[0.75, 0.15, 0.07, 0.03])[0])
        lines.append(Line(name=name, total=round(qty * unit, 2), rate=rate_of(rate), quantity=qty,
                          unit_price=unit, by_weight=by_weight))

    if category is Category.SUPERMARKET and rng.random() < 0.25:
        target = rng.choice([ln for ln in lines if ln.total > 0.5] or lines)
        discount = round(min(target.total * rng.uniform(0.1, 0.3), 1.50), 2) or 0.05
        lines.insert(lines.index(target) + 1,
                     Line(name="ΕΚΠΤΩΣΗ", total=-discount, rate=target.rate, is_discount=True))
    return lines


def vat_analysis(lines: list[Line]) -> list[VatLine]:
    """Per-rate analysis the way a fiscal register prints it: net = gross / (1 + r)."""
    gross: dict[int, float] = {}
    for line in lines:
        gross[line.rate] = round(gross.get(line.rate, 0.0) + line.total, 2)
    out = []
    for rate in sorted(gross):
        net = round(gross[rate] / (1 + rate / 100), 2)
        out.append(VatLine(rate=float(rate), net=net, vat=round(gross[rate] - net, 2)))
    return out


def make_receipt(rng: random.Random, reference_date: date) -> ReceiptContent:
    category = rng.choices(list(CATEGORY_WEIGHTS), weights=list(CATEGORY_WEIGHTS.values()))[0]
    island = rng.random() < 0.12
    lines = _lines(rng, category, island)
    total = round(sum(ln.total for ln in lines), 2)

    payment = PaymentMethod.CARD if rng.random() < 0.65 else PaymentMethod.CASH
    cash_given = None
    if payment is PaymentMethod.CASH:
        cash_given = next((float(n) for n in (5, 10, 20, 50, 100, 200, 500) if n >= total), float(int(total) + 1))
    content = ReceiptContent(
        merchant=_merchant(rng, category, island),
        category=category,
        issue_date=reference_date - timedelta(days=rng.randint(0, 600)),
        issue_time=f"{rng.randint(7, 22):02d}:{rng.randint(0, 59):02d}",
        receipt_no=rng.randint(1, 99999),
        register_id=f"{rng.choice(['ΕΑΒ', 'ΣΓΤ', 'ΚΛΜ'])}{rng.randint(10_000_000, 99_999_999)}",
        lines=lines,
        payment=payment,
        cash_given=cash_given,
        card_last4=f"{rng.randint(0, 9999):04d}" if payment is PaymentMethod.CARD else None,
        mark=f"4000{rng.randint(10**10, 10**11 - 1)}" if rng.random() < 0.85 else None,
        show_time=rng.random() < 0.95,
    )
    content.vat = vat_analysis(lines)
    return content


def to_extraction(c: ReceiptContent, printed: dict[str, bool]) -> ReceiptExtraction:
    """Ground truth: exactly what is printed. `printed` says which optional parts the layout showed."""
    items = []
    for line in c.lines:
        show_qty = printed.get("item_quantities", False) or line.by_weight or line.quantity != 1
        items.append(LineItem(
            name=line.name,
            quantity=line.quantity if (show_qty and not line.is_discount) else None,
            unit_price=line.unit_price if (show_qty and not line.is_discount) else None,
            total=line.total,
        ))
    net_total = round(sum(v.net or 0 for v in c.vat), 2)
    vat_total = round(sum(v.vat or 0 for v in c.vat), 2)
    return ReceiptExtraction(
        merchant_name=c.merchant.name,
        merchant_vat_id=c.merchant.afm,
        issue_date=c.issue_date,
        issue_time=c.issue_time if c.show_time else None,
        items=items,
        vat_breakdown=c.vat,
        net_total=net_total,
        vat_total=vat_total,
        total=c.total,
        payment_method=c.payment,
        category=c.category,
        mydata_mark=c.mark,
    )
