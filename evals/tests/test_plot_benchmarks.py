"""The benchmark charts draw from the committed numbers, in both themes, as valid SVG."""

import json
import xml.etree.ElementTree as ET

import pytest

pytest.importorskip("matplotlib")

from evals import plot_benchmarks as pb  # noqa: E402


@pytest.fixture(scope="module")
def data():
    return json.loads((pb.OUT / "data.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", list(pb.CHARTS))
@pytest.mark.parametrize("theme", list(pb.THEMES))
def test_every_chart_is_valid_svg_in_both_themes(data, name, theme, monkeypatch, tmp_path):
    monkeypatch.setenv("MPLCONFIGDIR", str(tmp_path))
    root = ET.fromstring(pb.CHARTS[name](data, theme))
    assert root.tag.endswith("svg")
    assert pb.THEMES[theme]["surface"] in ET.tostring(root, encoding="unicode")


def test_the_page_shows_every_chart_and_its_table(data):
    page = pb.page(data)
    for name in pb.CHARTS:
        assert f"benchmarks/{name}-dark.svg" in page and f"benchmarks/{name}-light.svg" in page
    shipped = next(r for r in data["progress"] if r["role"] == "shipped")
    assert pb.pct(shipped["datasets"]["gr_synth_test"]["value"], 1) in page


def test_fields_not_measured_are_marked_not_zero():
    assert pb._not_measured("P0-regex_v1", "merchant_vat_id")
    assert not pb._not_measured("P0-regex_v1", "total")
    assert pb._not_measured("EXP-001-p1-ppocr_el-qwen35-2b", "mydata_mark")
    assert not pb._not_measured(pb.SHIPPED, "mydata_mark")
