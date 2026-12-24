import io
import json

import pytest
from app.llm import FakeLlmClient
from app.llm.prompts import PROMPT_VERSION, SYSTEM_PROMPT, guided_schema
from app.pipeline.strategies import STRATEGIES
from app.pipeline.strategies.llm import NUEXTRACT_TEMPLATE, NuExtractStrategy, VlmStrategy
from app.schemas import ReceiptExtraction
from PIL import Image


@pytest.fixture
def photo() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (900, 2400), "white").save(buf, format="JPEG")
    return buf.getvalue()


def test_vlm_returns_the_parsed_extraction(photo, good_receipt):
    fake = FakeLlmClient(good_receipt.model_dump_json())
    res = VlmStrategy(fake, max_side=1200).extract(photo)
    assert res.error is None and res.extraction == good_receipt
    assert res.usage["sent_px"] == [450, 1200] and res.usage["finish_reason"] == "stop"


def test_vlm_takes_the_prompt_version_of_p1(photo):
    """EXP-002 compares readers, so the vision model gets P1's winning prompt: its wording and field order."""
    fake = FakeLlmClient("{}")
    strategy = VlmStrategy(fake, prompt="extract-v1-order")
    strategy.extract(photo)
    call = fake.calls[0]
    order = list(call["json_schema"]["properties"])
    assert order == list(guided_schema("extract-v1-order")["properties"]) != list(guided_schema()["properties"])
    assert order.index("total") < order.index("vat_breakdown")  # the totals-first order
    assert strategy.describe()["prompt_version"] == "extract-v1-order"
    with pytest.raises(KeyError):
        VlmStrategy(fake, prompt="extract-v9")


def test_vlm_request_has_image_prompt_and_guided_schema(photo):
    fake = FakeLlmClient("{}")
    VlmStrategy(fake).extract(photo)
    call = fake.calls[0]
    system, user = call["messages"]
    assert system["content"].startswith(SYSTEM_PROMPT.split("\n", 1)[0])
    assert user["content"][0]["image_url"]["url"].startswith("data:image/png;base64,")
    assert set(call["json_schema"]["properties"]) == set(ReceiptExtraction.model_fields)
    assert call["chat_template_kwargs"]["enable_thinking"] is False


def test_vlm_invalid_output_is_a_scored_failure_with_raw_text(photo):
    res = VlmStrategy(FakeLlmClient("Sorry, I can't help with that.")).extract(photo)
    assert res.extraction is None and res.error.startswith("invalid JSON")
    assert res.usage["raw_output"] == "Sorry, I can't help with that."


def test_vlm_truncated_output_is_flagged(photo):
    class Truncating(FakeLlmClient):
        def chat(self, *a, **kw):
            r = super().chat(*a, **kw)
            r.finish_reason = "length"
            return r

    res = VlmStrategy(Truncating('{"total": 3.5, "items": [{"name": "Α')).extract(photo)
    assert res.extraction is None and "cut off at max_tokens" in res.error


def test_vlm_unguided_sends_no_schema(photo):
    fake = FakeLlmClient("{}")
    VlmStrategy(fake, guided=False).extract(photo)
    assert fake.calls[0]["json_schema"] is None


def test_nuextract_sends_template_and_no_system_prompt(photo):
    fake = FakeLlmClient(json.dumps({"total": 12.4, "issue_date": "2026-12-18", "issue_time": "2026-12-18T18:42:00",
                                     "payment_method": "card", "items": [], "vat_breakdown": []}))
    res = NuExtractStrategy(fake).extract(photo)
    call = fake.calls[0]
    assert [m["role"] for m in call["messages"]] == ["user"]
    assert call["json_schema"] is None
    assert json.loads(call["chat_template_kwargs"]["template"]) == NUEXTRACT_TEMPLATE
    assert res.extraction.total == 12.4 and res.extraction.issue_time == "18:42"


def test_nuextract_template_covers_the_schema():
    assert set(NUEXTRACT_TEMPLATE) == set(ReceiptExtraction.model_fields)


def test_strategies_are_registered_and_describe_themselves():
    for name in ("vlm", "vlm_nuextract"):
        s = STRATEGIES[name](client=FakeLlmClient("{}"))
        d = s.describe()
        assert d["name"] == name and d["llm"]["client"] == "fake" and "api_key" not in d["llm"]
    assert STRATEGIES["vlm"](client=FakeLlmClient("{}")).describe()["prompt_version"] == PROMPT_VERSION


def test_client_and_settings_together_is_an_error():
    with pytest.raises(TypeError, match="either a client or LLM settings"):
        VlmStrategy(FakeLlmClient("{}"), model="x")
