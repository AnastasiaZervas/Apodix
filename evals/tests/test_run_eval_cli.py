import pytest

from evals.run_eval import parse_params


def test_params_are_json_when_possible():
    assert parse_params(["max_side=1280", "guided=false", "model=qwen35-4b", "x={\"a\": 1}"]) == {
        "max_side": 1280, "guided": False, "model": "qwen35-4b", "x": {"a": 1}}


def test_param_without_equals_is_rejected():
    with pytest.raises(SystemExit):
        parse_params(["max_side"])
