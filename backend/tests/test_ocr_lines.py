import json

import cv2
import numpy as np
import pytest
from app.llm import FakeLlmClient
from app.pipeline.ocr.line_engines import GreekOcrEngine, LineTesseractEngine, to_strip
from app.pipeline.ocr.lines import blank_qr_codes, deskew, page_lines, rotate, segment_lines
from app.pipeline.ocr.paddle_vl import TASK_PROMPT, PaddleVlOcrEngine
from app.pipeline.strategies import OCR_ENGINES, STRATEGIES
from app.pipeline.strategies.ocr_llm import OcrLlmStrategy

LINES = ["SUPERMARKET 24", "TOTAL 12.50", "CARD 1234", "THANK YOU"]


def _page(lines=LINES, angle: float = 0.0) -> np.ndarray:
    img = np.full((60 + 45 * len(lines), 420), 235, np.uint8)
    for i, text in enumerate(lines):
        cv2.putText(img, text, (20, 50 + 45 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.8, 40, 2)
    return rotate(img, angle, border=235)


def _png(gray: np.ndarray) -> bytes:
    return cv2.imencode(".png", gray)[1].tobytes()


def test_segmenter_finds_each_line_top_to_bottom():
    boxes = segment_lines(_page())
    assert len(boxes) == len(LINES)
    assert [b.y0 for b in boxes] == sorted(b.y0 for b in boxes)
    assert all(b.height < 45 for b in boxes)


def test_specks_are_not_lines():
    page = _page()
    rng = np.random.default_rng(0)
    for y, x in zip(rng.integers(0, page.shape[0], 40), rng.integers(0, page.shape[1], 40), strict=True):
        page[y, x] = 0
    assert len(segment_lines(page)) == len(LINES)


@pytest.mark.parametrize("angle", [-3.0, 2.0])
def test_deskew_recovers_small_rotation(angle):
    straight, estimated = deskew(_page(angle=angle))
    assert abs(estimated + angle) <= 0.5
    assert len(segment_lines(straight)) == len(LINES)


def test_qr_code_is_blanked_before_segmentation():
    page = _page()
    canvas = np.full((page.shape[0] + 200, page.shape[1]), 235, np.uint8)
    canvas[: page.shape[0]] = page
    rng = np.random.default_rng(1)
    cells = rng.integers(0, 2, (21, 21)).astype(np.uint8) * 200 + 30  # QR-like grid of modules
    canvas[page.shape[0] + 30: page.shape[0] + 30 + 147, 130:277] = cv2.resize(cells, (147, 147),
                                                                                interpolation=cv2.INTER_NEAREST)
    blanked, found = blank_qr_codes(canvas)
    assert found == 1 and len(segment_lines(blanked)) == len(LINES)


def test_page_lines_reports_what_it_did():
    crops, info = page_lines(_png(_page(angle=1.5)))
    assert len(crops) == len(LINES) and info["lines"] == len(LINES) and "skew_deg" in info


def test_to_strip_has_recogniser_shape():
    strip = to_strip(np.full((30, 300), 255, np.uint8))
    assert strip.shape == (48, 480) and strip.dtype == np.float32 and strip.max() == 1.0


class FakeRecognizer:
    def __init__(self):
        self.batches = []

    def recognize(self, strips, bs=16):
        self.batches.append(strips)
        return [(f"w{s.shape[1]}", 0.9) for s in strips]  # each strip named by its width


def test_greek_ocr_joins_recognised_lines_in_page_order():
    """Strips are batched narrowest first; every text must still come back to its own line."""
    fake = FakeRecognizer()
    engine = GreekOcrEngine(recognizer=fake)
    page = _png(_page())
    expected = [f"w{to_strip(c).shape[1]}" for c in page_lines(page)[0]]
    assert engine.read(page) == "\n".join(expected)
    assert all(s.shape[0] == 48 for b in fake.batches for s in b)


def test_greek_ocr_without_toolkit_says_how_to_install(monkeypatch):
    import builtins

    real_import = builtins.__import__

    def no_toolkit(name, *a, **kw):
        if name.startswith("greekocr") or name == "torch":
            raise ImportError(name)
        return real_import(name, *a, **kw)

    monkeypatch.setattr(builtins, "__import__", no_toolkit)
    with pytest.raises(RuntimeError, match="requirements-ocr.txt"):
        GreekOcrEngine().read(_png(_page()))


def test_greek_ocr_describe_pins_model_and_toolkit():
    d = GreekOcrEngine(recognizer=FakeRecognizer()).describe()
    assert d["revision"] and d["toolkit_commit"] and d["segmenter"] == "projection-v2"


def test_tesseract_lines_reads_each_line():
    pytest.importorskip("shutil").which("tesseract") or pytest.skip("tesseract not installed")
    text = LineTesseractEngine().read(_png(_page()))
    assert len(text.splitlines()) == len(LINES) and "12.50" in text  # letters may come back as Greek look-alikes


def test_paddle_vl_sends_image_and_task_prompt():
    fake = FakeLlmClient("ΣΥΝΟΛΟ 12,50\n")
    engine = PaddleVlOcrEngine(fake)
    assert engine.read(_png(_page())) == "ΣΥΝΟΛΟ 12,50"
    content = fake.calls[0]["messages"][0]["content"]
    assert content[0]["type"] == "image_url" and content[1]["text"] == TASK_PROMPT
    assert fake.calls[0]["json_schema"] is None


class FixedOcr:
    name = "fixed"

    def __init__(self, text):
        self.text = text

    def read(self, image):
        return self.text

    def describe(self):
        return {"name": self.name}


def test_ocr_llm_sends_fenced_transcript_and_keeps_it(good_receipt):
    fake = FakeLlmClient(good_receipt.model_dump_json())
    res = OcrLlmStrategy(FixedOcr("ΣΚΛΑΒΕΝΙΤΗΣ\nΣΥΝΟΛΟ 11,20"), fake).extract(b"img")
    assert res.extraction == good_receipt and res.ocr_text == "ΣΚΛΑΒΕΝΙΤΗΣ\nΣΥΝΟΛΟ 11,20"
    user = fake.calls[0]["messages"][1]["content"]
    assert "<receipt_ocr>\nΣΚΛΑΒΕΝΙΤΗΣ\nΣΥΝΟΛΟ 11,20\n</receipt_ocr>" in user
    assert fake.calls[0]["json_schema"] is not None


def test_ocr_llm_with_empty_transcript_does_not_call_the_model():
    fake = FakeLlmClient("{}")
    res = OcrLlmStrategy(FixedOcr("  \n"), fake).extract(b"img")
    assert res.extraction is None and res.error == "OCR returned no text" and fake.calls == []


def test_ocr_llm_picks_engine_by_name():
    s = STRATEGIES["ocr_llm"](ocr="tesseract_lines", client=FakeLlmClient("{}"))
    assert s.name == "ocr_llm[tesseract_lines]" and s.describe()["ocr"]["name"] == "tesseract_lines"


def test_all_ocr_engines_are_registered():
    assert {"tesseract", "tesseract_line", "tesseract_lines", "greek_ocr", "greek_ocr_x1",
            "paddle_vl", "ppocr_el"} <= set(OCR_ENGINES)


def test_greek_ocr_release_is_downloaded_as_real_files(monkeypatch, tmp_path):
    """The toolkit rejects symlinked release files, which is all the Hugging Face cache holds."""
    huggingface_hub = pytest.importorskip("huggingface_hub")  # optional OCR dependency (requirements-ocr.txt)
    from app.pipeline.ocr import line_engines

    calls = {}
    monkeypatch.setattr(line_engines, "GREEK_OCR_CACHE", tmp_path)
    monkeypatch.setattr(huggingface_hub, "snapshot_download", lambda repo, **kw: calls.update(kw) or "")
    d = GreekOcrEngine(model_dir=None)._release_dir()
    assert calls["local_dir"] == tmp_path / line_engines.GREEK_OCR_REVISION
    assert calls["revision"] == line_engines.GREEK_OCR_REVISION and d == calls["local_dir"] / "x2"


def test_ppocr_regions_are_joined_into_printed_lines():
    """PP-OCR finds regions; one receipt line can be two (name left, amount right)."""
    from app.pipeline.ocr.ppocr import group_lines

    def box(x0, y0, x1, y1):
        return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]

    boxes = [box(400, 102, 470, 128), box(10, 100, 200, 126),   # one line, given right to left
             box(10, 140, 150, 166),                              # the next line
             box(12, 60, 220, 86)]                                # a line above, given last
    lines = group_lines(boxes, ["14,64 Γ", "ΚΡΑΣΙ ΧΥΜΑ", "ΦΡΑΠΕ", "ΑΠΟΔΕΙΞΗ"], [0.9, 0.8, 0.95, 0.99])
    assert [t for t, _ in lines] == ["ΑΠΟΔΕΙΞΗ", "ΚΡΑΣΙ ΧΥΜΑ 14,64 Γ", "ΦΡΑΠΕ"]
    assert lines[1][1] == pytest.approx(0.85)


def test_ppocr_keys_come_from_the_official_inference_yml(tmp_path):
    from app.pipeline.ocr.ppocr import write_keys

    yml = tmp_path / "inference.yml"
    yml.write_text("PostProcess:\n  name: CTCLabelDecode\n  character_dict:\n  - 'Α'\n  - 'Ω'\n  - '%'\n",
                   encoding="utf-8")
    assert write_keys(yml, tmp_path / "keys.txt").read_text(encoding="utf-8") == "Α\nΩ\n%\n"


def test_greek_ocr_batches_are_bounded_by_padded_width_not_only_count():
    """A batch costs count x its widest strip; 32 wide strips peaked at 6.5 GB for one receipt."""
    from app.pipeline.ocr.line_engines import width_batches

    widths = [3000, 200, 2000, 150, 2600, 180, 900]
    batches = width_batches(widths, max_count=32, max_width=4000)
    assert sorted(i for b in batches for i in b) == list(range(len(widths)))  # every strip, once
    for b in batches:
        assert len(b) == 1 or len(b) * max(widths[i] for i in b) <= 4000
    assert width_batches([100] * 50, max_count=32, max_width=10**6) == [list(range(32)), list(range(32, 50))]
    assert width_batches([9000], max_count=32, max_width=4000) == [[0]]  # too wide: alone, not dropped


def test_large_photos_are_scaled_to_the_pixel_cap_before_segmentation():
    """A 12 MP phone photo made the segmenter see 344 'lines' and the recogniser pass 6 GB (CORD)."""
    from app.pipeline.ocr.lines import decode_gray

    img = np.full((3000, 2000, 3), 255, np.uint8)
    ok, png = cv2.imencode(".png", img)
    gray, info = decode_gray(png.tobytes(), flatten=False, max_pixels=1_500_000)
    assert gray.shape[0] * gray.shape[1] <= 1_500_000 and info["scale"] == pytest.approx(0.5, abs=0.01)
    small, info = decode_gray(png.tobytes(), flatten=False, max_pixels=10**8)
    assert small.shape == (3000, 2000) and info["scale"] == 1.0  # below the cap: untouched


def test_implausibly_wide_strips_are_not_sent_to_the_recogniser(monkeypatch):
    from app.pipeline.ocr import line_engines

    fake = FakeRecognizer()
    engine = GreekOcrEngine(recognizer=fake)
    monkeypatch.setattr(line_engines, "MAX_STRIP_WIDTH", 300)
    lines = engine.read_lines(_png(_page()))
    sent = [s for b in fake.batches for s in b]
    assert all(s.shape[1] <= 300 for s in sent)
    assert len(lines) == len(LINES)  # skipped strips keep their place, as empty lines


def test_freed_memory_is_handed_back_after_every_image(monkeypatch):
    """Each batch has its own width; glibc kept the freed buffers and a run grew ~20 MB a receipt."""
    from app.pipeline.ocr import line_engines

    calls = []
    monkeypatch.setattr(line_engines, "_MALLOC_TRIM", lambda pad: calls.append(pad))
    engine = GreekOcrEngine(recognizer=FakeRecognizer())
    engine.read_lines(_png(_page()))
    engine.read_lines(_png(_page()))
    assert calls == [0, 0]


def test_ocr_llm_sends_its_prompt_version_and_salvages_when_asked():
    reply = json.dumps({"merchant_name": "ΑΒ", "total": 11.2, "issue_date": "2026-13-09"})
    fake = FakeLlmClient(reply)
    strategy = OcrLlmStrategy(FixedOcr("ΑΒ\nΣΥΝΟΛΟ 11,20"), fake, prompt="extract-v2", salvage=True)
    res = strategy.extract(b"img")
    call = fake.calls[0]
    assert "day first" in call["messages"][0]["content"]
    assert list(call["json_schema"]["properties"])[4] == "total"  # the grammar gets the v2 order
    assert res.extraction.total == 11.2 and res.extraction.issue_date is None
    assert res.usage["output_keys"] == ["merchant_name", "total", "issue_date"]  # what the model wrote, in order
    assert strategy.describe()["prompt_version"] == "extract-v2" and strategy.describe()["salvage"] is True
    with pytest.raises(KeyError):
        OcrLlmStrategy(FixedOcr("x"), fake, prompt="extract-v9")
