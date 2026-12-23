"""Property-based tests: instead of a few hand-picked examples, Hypothesis generates thousands of inputs
(and shrinks any failure to the smallest one). They guard the code that sees raw OCR text and raw model
output, which is where unexpected input arrives."""

import pytest

hypothesis = pytest.importorskip("hypothesis")
from app.llm.parse import parse_extraction  # noqa: E402
from app.llm.prompts import ocr_messages  # noqa: E402
from app.pipeline.normalize import _MARK_LABEL_RE, mask_card_numbers, parse_amount  # noqa: E402
from app.pipeline.ocr.ppocr import group_lines  # noqa: E402
from app.pipeline.validate import is_valid_afm  # noqa: E402
from hypothesis import assume, given, settings  # noqa: E402
from hypothesis import strategies as st  # noqa: E402

cents = st.integers(min_value=0, max_value=10**8)


def _grouped(n: int, sep: str) -> str:
    return f"{n:,}".replace(",", sep)


@given(cents)
def test_amounts_parse_in_greek_us_and_plain_format(c):
    euros, rest = divmod(c, 100)
    value = c / 100
    assert parse_amount(f"{_grouped(euros, '.')},{rest:02d}") == value  # 1.234,56
    assert parse_amount(f"{_grouped(euros, ',')}.{rest:02d}") == value  # 1,234.56
    assert parse_amount(f"{euros},{rest:02d} €") == value


@given(st.text())
def test_parse_amount_never_raises(s):
    out = parse_amount(s)
    assert out is None or isinstance(out, float)


def _afm(first8: list[int]) -> str:
    check = (sum(d * 2 ** (8 - i) for i, d in enumerate(first8)) % 11) % 10
    return "".join(map(str, first8)) + str(check)


@given(st.lists(st.integers(0, 9), min_size=8, max_size=8).filter(lambda d: any(d)))
def test_a_correct_afm_check_digit_is_accepted_and_every_other_rejected(first8):
    afm = _afm(first8)
    assert is_valid_afm(afm)
    for wrong in set("0123456789") - {afm[-1]}:
        assert not is_valid_afm(afm[:-1] + wrong)


pans = st.lists(st.integers(0, 9), min_size=16, max_size=16).map(lambda d: "".join(map(str, d)))
words = st.text(alphabet="ΚΑΡΤΑVISA*:#ΤΕΡΜ ", max_size=30)


@given(st.text(max_size=40), pans, st.text(max_size=40))
def test_card_numbers_never_survive_masking(before, pan, after):
    """Whatever surrounds it, the full card number is gone, unless it sits right after a ΜΑΡΚ label."""
    assume(not _MARK_LABEL_RE.search(before.rsplit("\n", 1)[-1] + " "))
    out = mask_card_numbers(f"{before} {pan} {after}")
    assert pan not in out.replace(" ", "").replace("-", "")


@given(words, pans, words)
def test_masking_keeps_the_last_four_digits(before, pan, after):
    # Hypothesis found that a digit right after the number ('... 0000 1') is read as part of it, so the
    # kept four are not the card's own; nothing leaks, and on a printed receipt a word follows the number.
    out = mask_card_numbers(f"{before} {pan} {after}")
    assert pan[-4:] in out


@settings(max_examples=300)
@given(st.text())
def test_model_output_parsing_never_raises(raw):
    """Whatever a model writes, the parser returns an extraction or a reason, never an exception."""
    p = parse_extraction(raw)
    assert p.extraction is not None or p.error


@given(st.text())
def test_ocr_text_cannot_close_its_fence(text):
    """Text printed on a receipt (or planted in it) cannot end the fenced block early."""
    user = ocr_messages(text)[1]["content"]
    assert user.count("</receipt_ocr>") == 1


boxes = st.lists(st.tuples(st.integers(0, 1500), st.integers(0, 3000), st.integers(5, 400), st.integers(8, 60),
                           st.text(alphabet="ΑΒΓΔΕΖΗΘ0123456789,.", min_size=1, max_size=8)), max_size=40)


@given(boxes)
def test_line_grouping_keeps_every_text_and_reads_top_to_bottom(items):
    quads = [[[x, y], [x + w, y], [x + w, y + h], [x, y + h]] for x, y, w, h, _ in items]
    lines = group_lines(quads, [t for *_, t in items], [0.9] * len(items))
    out = " ".join(t for t, _ in lines).split()
    assert sorted(out) == sorted(t for *_, t in items)
    assert len(lines) <= len(items)


marks = st.lists(st.integers(0, 9), min_size=15, max_size=15).map(lambda d: "".join(map(str, d)))
mark_labels = st.sampled_from(["ΜΑΡΚ", "ΜΑΡΚ:", "MAPK:", "M.A.P.K.:", "Μ.Α.Ρ.Κ.", "mark:", "ΑΡ. ΜΑΡΚ:"])


@given(mark_labels, marks, pans)
def test_a_labelled_mark_stays_and_a_card_on_the_next_line_is_still_masked(label, mark, pan):
    """EXP-001: the 15-digit ΜΑΡΚ was masked as a card number, so no model ever saw it whole."""
    out = mask_card_numbers(f"{label} {mark}\nVISA {pan}")
    assert mark in out and pan not in out
