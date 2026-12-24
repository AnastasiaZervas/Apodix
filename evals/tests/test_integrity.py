"""The bytes behind every result are the bytes we recorded: datasets match the manifest and every model
is pinned to a commit, so a rerun next year reads the same data with the same weights."""

import re

import pytest
from app.pipeline.ocr import line_engines, ppocr

from evals.datasets.fetch import is_valid, load_manifest
from scripts import serve

COMMIT = re.compile(r"[0-9a-f]{40}")
SPECS = load_manifest()
FILES = [(name, f) for name, spec in SPECS.items() for f in spec.files]


@pytest.mark.parametrize("name, f", FILES, ids=[f"{n}:{f.path.rsplit('/', 1)[-1]}" for n, f in FILES])
def test_downloaded_dataset_files_match_the_manifest(name, f):
    """Size and SHA-256 of every downloaded file (skipped where the data is not present, as in CI)."""
    path = SPECS[name].local_path(f)
    if not path.exists():
        pytest.skip(f"{name} not downloaded (scripts/fetch_data.py)")
    assert is_valid(path, f), f"{path} differs from data/MANIFEST.yaml: re-run scripts/fetch_data.py"


def test_every_dataset_is_pinned_to_a_commit():
    for name, spec in SPECS.items():
        assert COMMIT.fullmatch(spec.revision), name
        assert all(re.fullmatch(r"[0-9a-f]{64}", f.sha256) for f in spec.files), name


def test_every_model_is_pinned_to_a_commit():
    revisions = {f"vllm:{n}": serve.profile(n)["revision"] for n in serve.load_profiles()["profiles"]}
    revisions["greek_ocr"] = line_engines.GREEK_OCR_REVISION
    revisions["greek_ocr toolkit"] = line_engines.GREEK_OCR_TOOLKIT_COMMIT
    revisions |= {f"ppocr det {k}": rev for k, (_, rev) in ppocr.PPOCR_DETECTORS.items()}
    revisions["ppocr rec el"] = ppocr.PPOCR_REC_EL[1]
    loose = {k: v for k, v in revisions.items() if not COMMIT.fullmatch(v)}
    assert not loose, f"not pinned to a 40-character commit: {loose}"


def test_the_server_image_is_pinned_to_a_release():
    assert re.fullmatch(r"vllm/vllm-openai:v\d+\.\d+\.\d+", serve.load_profiles()["image"])
