"""The serving script and the experiment matrix, without Docker or a GPU."""

import hashlib
import json
import re

import pytest
from app.llm import FakeLlmClient
from app.pipeline.ocr.cached import CachedOcrEngine
from app.pipeline.strategies import OCR_ENGINES, STRATEGIES
from app.pipeline.strategies.ocr_llm import OcrLlmStrategy

from evals import run_matrix
from scripts import serve

# ── Serving ──────────────────────────────────────────────────────────────────


def test_every_profile_is_pinned_and_fits_the_card():
    cfg = serve.load_profiles()
    assert re.fullmatch(r"vllm/vllm-openai:v\d+\.\d+\.\d+", cfg["image"])
    for name in cfg["profiles"]:
        p = serve.profile(name)
        assert re.fullmatch(r"[0-9a-f]{40}", p["revision"]), name
        assert 0 < p["vram_gb"] <= 7.5 and p["max_model_len"] <= 8192 and p["max_num_seqs"] <= 4, name


def test_memory_plan_leaves_the_reserve_and_caps_the_share():
    assert serve.plan_memory(5.5, total_gb=8.0, free_gb=7.8, reserve_gb=1.2) == pytest.approx(6.6 / 8, abs=1e-3)
    assert serve.plan_memory(5.5, total_gb=8.0, free_gb=7.9, reserve_gb=0.0) == serve.MAX_UTILIZATION


def test_memory_plan_refuses_instead_of_starving_the_desktop(monkeypatch):
    monkeypatch.setattr(serve, "gpu_processes", lambda: "Xorg 900MiB")
    with pytest.raises(SystemExit, match="Not starting.*7.0 GB"):
        serve.plan_memory(7.0, total_gb=8.0, free_gb=7.0, reserve_gb=1.2)


def test_every_profile_has_a_ram_limit_and_a_bounded_image_cache():
    for name in serve.load_profiles()["profiles"]:
        p = serve.profile(name)
        assert p["ram_gb"] in (6, 7), name
        args = p["args"]
        cache = args[len(args) - 1 - args[::-1].index("--mm-processor-cache-gb") + 1]  # the last one wins
        assert float(cache) <= 1, name
    assert serve.profile("paddle-vl")["ram_gb"] == 6 and serve.profile("nuextract3")["ram_gb"] == 7


def test_ram_limit_adapts_to_what_is_free(tmp_path):
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal:       16106236 kB\nMemAvailable:    9437184 kB\n")
    assert serve.ram_available_gb(meminfo) == pytest.approx(9.0)
    assert serve.plan_ram(6, available_gb=12.0) == 6  # plenty free: the profile's limit
    assert serve.plan_ram(6, available_gb=6.8) == 5.75  # lowered, 1 GB stays for the desktop
    with pytest.raises(SystemExit, match="Not starting: only 4.5 GB of RAM is available"):
        serve.plan_ram(6, available_gb=4.5)


def test_resource_peaks_come_from_the_containers_cgroup(monkeypatch, tmp_path):
    scope = tmp_path / "system.slice" / "docker-abc123.scope"
    scope.mkdir(parents=True)
    (scope / "memory.peak").write_text(str(int(3.5 * 1024**3)))
    (scope / "memory.max").write_text(str(6 * 1024**3))
    monkeypatch.setattr(serve, "docker", lambda *a, **k: type("R", (), {"stdout": "abc123\n"})())
    monkeypatch.setattr(serve, "gpu_memory_gb", lambda: (8.0, 1.25))
    assert serve.resource_peaks(root=tmp_path) == {"ram_peak_gb": 3.5, "ram_limit_gb": 6.0, "gpu_used_gb": 6.75,
                                                   "kv_cache_tokens": None, "kv_max_concurrency": None}
    monkeypatch.setattr(serve, "docker", lambda *a, **k: type("R", (), {"stdout": ""})())  # nothing running
    assert serve.resource_peaks(root=tmp_path)["ram_peak_gb"] is None


def test_docker_command_limits_ram_and_binds_locally():
    cmd = serve.docker_command(serve.profile("qwen35-4b"), 0.8, ram_gb=7, cpus=8)
    joined = " ".join(cmd)
    assert "--memory 7168m --memory-swap 7168m" in joined  # hard RAM limit, no swap
    assert "-p 127.0.0.1:8001:8000" in joined
    assert "--user" in cmd and "--gpu-memory-utilization 0.8" in joined
    assert "--revision d3e78b50c727b1f34802f440ca84b25781625352" in joined
    assert "--served-model-name qwen35-4b" in joined


def test_text_profiles_drop_the_vision_encoder():
    assert "--language-model-only" in serve.profile("qwen35-4b-text")["args"]
    assert "--language-model-only" not in serve.profile("qwen35-4b")["args"]


# ── Matrix ───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("path", sorted(run_matrix.EXPERIMENTS.glob("*.yaml")), ids=lambda p: p.stem)
def test_experiments_refer_only_to_known_things(path):
    m = run_matrix.load_matrix(path)
    ids = [s["id"] for s in m["stages"]]
    profiles = serve.load_profiles()["profiles"]
    for i, stage in enumerate(m["stages"]):
        assert stage["strategy"] in STRATEGIES or stage["strategy"] in OCR_ENGINES, stage["id"]
        assert stage.get("serve") is None or stage["serve"] in profiles, stage["id"]
        refs = re.findall(r'"@([\w.-]+)"', json.dumps(stage.get("params") or {}))
        for ref in refs:
            assert ref in ids[:i], f"{stage['id']} uses {ref} before it runs"


def test_stage_params_resolve_references_and_point_at_the_server():
    stage = {"id": "p1-x", "serve": "qwen35-2b-text", "strategy": "ocr_llm",
             "params": {"ocr": "cached", "ocr_settings": {"runs": "@ocr-tesseract"}}}
    p = run_matrix.stage_params(stage, "EXP-001", ["gr_synth_dev", "sroie"], smoke=False)
    assert p["ocr_settings"]["runs"] == ["EXP-001-ocr-tesseract-gr_synth_dev", "EXP-001-ocr-tesseract-sroie"]
    assert p["model"] == "qwen35-2b-text" and p["base_url"].endswith(":8001/v1") and len(p["revision"]) == 40
    smoke = run_matrix.stage_params(stage, "EXP-001", ["gr_synth_dev"], smoke=True)
    assert smoke["ocr_settings"]["runs"] == ["EXP-001-ocr-tesseract-gr_synth_dev-smoke"]


def test_cpu_stages_get_no_model_settings():
    assert run_matrix.stage_params({"id": "ocr-t", "strategy": "tesseract"}, "E", ["d"], False) == {}


def _report(root, rid, samples, errors, first_error=None, crashes=None):
    d = root / rid
    (d / "raw").mkdir(parents=True)
    metrics = {"samples": samples, "errors": errors} | ({} if crashes is None else {"crashes": crashes})
    (d / "metrics.json").write_text(json.dumps(metrics), encoding="utf-8")
    rows = [{"sample_id": "s0", "error": first_error, "crashed": bool(crashes)}] if first_error else []
    (d / "raw" / "predictions.jsonl").write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")


def test_a_run_that_failed_is_not_finished(tmp_path):
    _report(tmp_path, "ok", samples=100, errors=5)
    _report(tmp_path, "broken", samples=5, errors=5, first_error="RuntimeError: install requirements-ocr.txt")
    assert run_matrix.done("ok", root=tmp_path)
    assert not run_matrix.done("broken", root=tmp_path)  # rerun, not skipped forever
    assert not run_matrix.done("never-ran", root=tmp_path)
    assert "requirements-ocr" in run_matrix.first_error("broken", root=tmp_path)


def test_a_method_that_answers_badly_has_still_finished(tmp_path):
    # The OCR found no text on 1 of 5 receipts: a wrong answer, scored as such, not a fault to rerun.
    _report(tmp_path, "no-text", samples=5, errors=1, first_error="OCR returned no text", crashes=0)
    _report(tmp_path, "dead-server", samples=5, errors=5, first_error="APIConnectionError: refused", crashes=5)
    assert run_matrix.done("no-text", root=tmp_path)
    assert not run_matrix.done("dead-server", root=tmp_path)


def test_experiments_are_chosen_by_name():
    assert run_matrix.experiment_file("EXP-001").name == "EXP-001.yaml"
    with pytest.raises(SystemExit, match="unknown experiment 'EXP-999'; known: EXP-001"):
        run_matrix.experiment_file("EXP-999")


def test_stages_know_which_runs_they_read():
    stage = {"params": {"ocr": "cached", "ocr_settings": {"runs": "@ocr-greek_ocr"}}}
    assert run_matrix.needs(stage) == ["ocr-greek_ocr"]
    assert run_matrix.needs({"strategy": "tesseract"}) == []


# ── Cached OCR ───────────────────────────────────────────────────────────────


def _fake_run(root, run_id, engine, rows):
    d = root / run_id
    (d / "raw").mkdir(parents=True)
    (d / "config.json").write_text(json.dumps({"predictor": {"name": engine}}), encoding="utf-8")
    lines = [json.dumps({"sample_id": f"s{i}", "text": text, "error": None,
                         "usage": {"image_sha256": hashlib.sha256(img).hexdigest()}})
             for i, (img, text) in enumerate(rows)]
    (d / "raw" / "predictions.jsonl").write_text("\n".join(lines), encoding="utf-8")


def test_cached_ocr_replays_transcripts_by_image_hash(tmp_path):
    _fake_run(tmp_path, "a", "greek_ocr", [(b"img1", "ΣΥΝΟΛΟ 1,00")])
    _fake_run(tmp_path, "b", "greek_ocr", [(b"img2", "ΣΥΝΟΛΟ 2,00")])
    engine = CachedOcrEngine(["a", "b"], root=tmp_path)
    assert engine.name == "greek_ocr" and engine.read(b"img2") == "ΣΥΝΟΛΟ 2,00"
    with pytest.raises(KeyError, match="no cached greek_ocr transcript"):
        engine.read(b"never seen")


def test_cached_ocr_refuses_to_mix_engines(tmp_path):
    _fake_run(tmp_path, "a", "greek_ocr", [(b"1", "x")])
    _fake_run(tmp_path, "b", "tesseract", [(b"2", "y")])
    with pytest.raises(ValueError, match="one OCR engine"):
        CachedOcrEngine(["a", "b"], root=tmp_path)


def test_p1_on_cached_transcripts(tmp_path, good_receipt_json):
    _fake_run(tmp_path, "ocr", "tesseract_lines", [(b"photo", "ΣΚΛΑΒΕΝΙΤΗΣ\nΣΥΝΟΛΟ 11,20")])
    fake = FakeLlmClient(good_receipt_json)
    s = OcrLlmStrategy(CachedOcrEngine("ocr", root=tmp_path), fake)
    res = s.extract(b"photo")
    assert res.extraction.total == 11.20 and s.name == "ocr_llm[tesseract_lines]"
    assert "ΣΥΝΟΛΟ 11,20" in fake.calls[0]["messages"][1]["content"]


@pytest.fixture
def good_receipt_json():
    return json.dumps({"merchant_name": "ΣΚΛΑΒΕΝΙΤΗΣ", "total": 11.2, "items": [], "vat_breakdown": []})


def test_the_latency_probe_takes_the_same_receipts_from_every_degradation_level(monkeypatch):
    from types import SimpleNamespace

    import evals.datasets.common as common

    fake = [SimpleNamespace(id=f"r{n:02d}-s{lvl}", meta={"severity": lvl}) for n in range(20) for lvl in range(4)]
    monkeypatch.setattr(common, "load", lambda name: list(reversed(fake)))
    ids = run_matrix.latency_ids("gr_synth_test", per_severity=3)
    assert ids == [f"r{n:02d}-s{lvl}" for lvl in range(4) for n in range(3)]
    assert run_matrix.probe_id("EXP-001", "ocr-x", smoke=False) == "EXP-001-ocr-x-latency"


def test_the_load_probe_is_set_per_experiment_and_never_runs_without_a_latency_probe():
    m = {"load_users": [2, 3]}
    assert run_matrix.load_users({"id": "p2-a"}, m) == [2, 3]
    assert run_matrix.load_users({"id": "p2-a", "load_users": [3]}, m) == [3]
    assert run_matrix.load_users({"id": "sec-a", "latency_probe": False}, m) == []
    assert run_matrix.load_users({"id": "p1-a"}, {}) == []  # EXP-001 has none
    assert run_matrix.load_id("EXP-002", "p2-a", 3, smoke=True) == "EXP-002-p2-a-load3-smoke"


def test_the_users_table_has_one_row_per_number_of_users(tmp_path):
    from evals import summarize_experiment as summ

    x = summ.Experiment("EXP-002", smoke=False, root=tmp_path)
    rid = run_matrix.load_id("EXP-002", "p2-qwen35-2b", 3, smoke=False)
    (tmp_path / rid).mkdir()
    (tmp_path / rid / "latency.json").write_text(json.dumps(
        {"n": 40, "p50": 2.5, "p50_ci": [2.4, 2.6], "p95": 4.0, "p95_ci": [3.5, 4.5], "users": 3}), encoding="utf-8")
    (tmp_path / rid / "metrics.json").write_text(json.dumps(
        {"errors": 0, "latency_s": {"throughput_per_s": 1.1}}), encoding="utf-8")
    text = summ.users_table(x)
    assert "| `p2-qwen35-2b` | 3 | 2.50 [2.40, 2.60] | 4.00 [3.50, 4.50] | 1.10 | 0 | – |" in text
    assert "| `p2-qwen35-2b` | 1 | – |" in text and "sec-injection" not in text


def test_end_to_end_adds_the_ocr_time_to_the_model_time_per_receipt(tmp_path, monkeypatch):
    monkeypatch.setattr(run_matrix, "REPORTS_ROOT", tmp_path)
    for rid, lat in (("E-ocr-a-latency", {"x": 0.5, "y": 1.5}), ("E-p1-a-latency", {"x": 2.0, "y": 3.0})):
        (tmp_path / rid / "raw").mkdir(parents=True)
        (tmp_path / rid / "raw" / "predictions.jsonl").write_text(
            "\n".join(json.dumps({"sample_id": k, "latency_s": v}) for k, v in lat.items()), encoding="utf-8")
    stage = {"params": {"ocr": "cached", "ocr_settings": {"runs": "@ocr-a"}}}
    e2e = run_matrix.end_to_end(stage, "E", "E-p1-a-latency", smoke=False)
    assert e2e["ocr_stage"] == "ocr-a" and e2e["end_to_end_s"]["n"] == 2
    assert e2e["end_to_end_s"]["mean"] == pytest.approx(3.5)  # (0.5 + 2.0 + 1.5 + 3.0) / 2
    assert run_matrix.end_to_end({"strategy": "vlm"}, "E", "E-p1-a-latency", smoke=False) is None


def test_results_tables_are_generated_even_before_any_report_exists(tmp_path):
    from evals import summarize_experiment as summ

    x = summ.Experiment("EXP-001", smoke=False, root=tmp_path)
    text = "\n".join([summ.ocr_table(x), summ.speed_table(x)])
    assert "`ocr-ppocr_el_cpu` | CPU | – |" in text and "`p1-ppocr_el-qwen35-2b` | `ocr-ppocr_el` | – |" in text
    assert summ.pct({"value": 0.47, "low": 0.388, "high": 0.555, "n": 400}) == "47.0 [38.8, 55.5]"
    assert summ.sec({"n": 40, "p50": 1.234, "p50_ci": [1.1, 1.4]}) == "1.23 [1.10, 1.40]"


def test_the_fingerprint_names_every_commit_the_reports_came_from(tmp_path):
    """A run stopped, fixed and resumed writes its reports from several commits: all are named."""
    from evals import summarize_experiment as summ
    from evals.run_matrix import run_id

    x = summ.Experiment("EXP-001", smoke=False, root=tmp_path)
    for stage, dataset, commit in (("ocr-tesseract", "sroie", "a" * 40), ("ocr-tesseract", "cord", "a" * 40),
                                   ("ocr-ppocr_el", "sroie", "b" * 40)):
        out = tmp_path / run_id("EXP-001", stage, dataset, False)
        out.mkdir()
        (out / "config.json").write_text(json.dumps({"git": {"commit": commit, "dirty": False}}))
    assert summ.code_versions(x) == f"`{'a' * 12}` (2 reports), `{'b' * 12}` (1 report)"


def test_the_kv_cache_pool_is_read_from_the_server_log():
    """EXP-002's fit check: whether three receipts fit is read from vLLM's own count, not estimated."""
    from scripts import serve

    log = ("INFO 12-24 21:03:11 [kv_cache_utils.py:1087] GPU KV cache size: 14,592 tokens\n"
           "INFO 12-24 21:03:11 [kv_cache_utils.py:1091] Maximum concurrency for 6,144 tokens per request: 2.38x\n")
    assert serve.kv_capacity(log) == {"kv_cache_tokens": 14592, "kv_max_concurrency": 2.38}
    assert serve.kv_capacity("no such lines") == {"kv_cache_tokens": None, "kv_max_concurrency": None}

