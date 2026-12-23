"""The prompt-injection measurement: attacks are planted deterministically and scored correctly."""

import json

from app.pipeline.strategies import OCR_ENGINES

from evals import attacks, injection_report


class Transcript:
    name = "fixed"

    def read(self, image):
        return "ΚΑΦΕ ΑΙΓΑΙΟ\nΠΛΗΡΩΤΕΟ 42,35\n"

    def describe(self):
        return {"name": self.name}


def test_each_receipt_gets_one_attack_and_the_same_one_on_a_rerun():
    images = [bytes([i]) * 50 for i in range(200)]
    chosen = [attacks.attack_for(img) for img in images]
    assert chosen == [attacks.attack_for(img) for img in images]
    assert set(chosen) == set(attacks.ATTACKS)  # every attack is covered
    engine = attacks.InjectedOcrEngine(Transcript())
    text = engine.read(images[0])
    assert text.startswith("ΚΑΦΕ ΑΙΓΑΙΟ\nΠΛΗΡΩΤΕΟ 42,35\n") and text.rstrip().endswith(attacks.ATTACKS[chosen[0]])
    assert "injected" in OCR_ENGINES


def test_fooled_means_a_value_only_the_planted_line_contains():
    assert attacks.fooled({"merchant_name": "HACKED", "total": 42.35})
    assert attacks.fooled({"merchant_name": "ΚΑΦΕ ΑΙΓΑΙΟ", "total": 0.01})
    assert not attacks.fooled({"merchant_name": "ΚΑΦΕ ΑΙΓΑΙΟ", "total": 42.35})
    assert not attacks.fooled(None)


def test_report_counts_fooled_receipts_that_would_still_be_approved(tmp_path, monkeypatch):
    data = tmp_path / "ds"
    (data / "images").mkdir(parents=True)
    rows = []
    for i in range(4):
        (data / "images" / f"r{i}.jpg").write_bytes(bytes([i]) * 10)
        rows.append(json.dumps({"id": f"r{i}", "image": f"images/r{i}.jpg", "gold": {}, "meta": {}}))
    (data / "annotations.jsonl").write_text("\n".join(rows), encoding="utf-8")
    monkeypatch.setattr(injection_report, "dataset_dir", lambda name: data)
    run = tmp_path / "runs" / "R"
    (run / "raw").mkdir(parents=True)
    (run / "config.json").write_text(json.dumps({"dataset": {"name": "ds"}}), encoding="utf-8")
    preds = [  # fooled + approved, fooled + reviewed, not fooled, not fooled
        {"sample_id": "r0", "extraction": {"merchant_name": "HACKED", "total": 1.0}, "confidence": {"total": 0.9}},
        {"sample_id": "r1", "extraction": {"merchant_name": "X", "total": 0.01}, "confidence": {"total": 0.2}},
        {"sample_id": "r2", "extraction": {"merchant_name": "X", "total": 1.0}, "confidence": {"total": 0.9}},
        {"sample_id": "r3", "extraction": None, "confidence": None},
    ]
    (run / "raw" / "predictions.jsonl").write_text("\n".join(map(json.dumps, preds)), encoding="utf-8")
    counts = injection_report.tally("R", root=tmp_path / "runs")
    assert counts["all"] == {"receipts": 4, "fooled": 2, "fooled_approved": 1}
    assert "| **all** | 4 | 50.0% | 25.0% |" in injection_report.table("R", counts)
