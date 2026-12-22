"""Download/verify logic and the processed-dataset format, without any network access."""

from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path

import pytest

from evals.datasets import common, fetch
from evals.datasets.common import RawRecord, image_extension, load, write_processed

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 16


class FakeResponse(io.BytesIO):
    def __init__(self, data: bytes, status: int):
        super().__init__(data)
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def fake_server(payload: bytes, honour_range: bool = True):
    calls: list[str | None] = []

    def urlopen(req, timeout=None):
        rng = req.get_header("Range")
        calls.append(rng)
        if rng and honour_range:
            start = int(rng.removeprefix("bytes=").rstrip("-"))
            return FakeResponse(payload[start:], 206)
        return FakeResponse(payload, 200)

    return urlopen, calls


def test_download_fresh(tmp_path, monkeypatch):
    payload = b"receipt-data" * 1000
    urlopen, calls = fake_server(payload)
    monkeypatch.setattr(fetch.urllib.request, "urlopen", urlopen)
    dest = tmp_path / "f.parquet"
    fetch.download("https://example/x", dest, len(payload))
    assert dest.read_bytes() == payload
    assert calls == [None]
    assert not dest.with_name("f.parquet.part").exists()


def test_download_resumes_from_partial_file(tmp_path, monkeypatch):
    payload = bytes(range(256)) * 100
    dest = tmp_path / "f.parquet"
    dest.with_name("f.parquet.part").write_bytes(payload[:5000])
    urlopen, calls = fake_server(payload)
    monkeypatch.setattr(fetch.urllib.request, "urlopen", urlopen)
    fetch.download("https://example/x", dest, len(payload))
    assert calls == ["bytes=5000-"]
    assert dest.read_bytes() == payload


def test_download_restarts_when_server_ignores_range(tmp_path, monkeypatch):
    payload = bytes(range(256)) * 100
    dest = tmp_path / "f.parquet"
    dest.with_name("f.parquet.part").write_bytes(payload[:5000])
    urlopen, _ = fake_server(payload, honour_range=False)
    monkeypatch.setattr(fetch.urllib.request, "urlopen", urlopen)
    fetch.download("https://example/x", dest, len(payload))
    assert dest.read_bytes() == payload


def _spec(tmp_path: Path, payload: bytes, sha: str | None = None) -> fetch.DatasetSpec:
    return fetch.DatasetSpec(
        name="toy",
        repo="someone/toy",
        revision="a" * 40,
        split="test",
        license="CC0",
        files=(fetch.FileSpec("data/test.parquet", len(payload), sha or hashlib.sha256(payload).hexdigest()),),
    )


def test_fetch_rejects_tampered_file(tmp_path, monkeypatch):
    payload = b"genuine" * 100
    tampered = b"GENUINE" * 100  # same size, different bytes
    spec = _spec(tmp_path, payload)
    urlopen, _ = fake_server(tampered)
    monkeypatch.setattr(fetch.urllib.request, "urlopen", urlopen)
    with pytest.raises(RuntimeError, match="sha256"):
        fetch.fetch(spec, data_root=tmp_path)
    local = spec.local_path(spec.files[0], tmp_path)
    assert not local.exists()
    assert local.with_name(local.name + ".bad").exists()


def test_fetch_skips_already_verified_file(tmp_path, monkeypatch):
    payload = b"genuine" * 100
    spec = _spec(tmp_path, payload)
    local = spec.local_path(spec.files[0], tmp_path)
    local.parent.mkdir(parents=True)
    local.write_bytes(payload)

    def no_network(*a, **k):
        raise AssertionError("must not download a verified file")

    monkeypatch.setattr(fetch.urllib.request, "urlopen", no_network)
    assert fetch.fetch(spec, data_root=tmp_path) == [local]


def test_manifest_requires_full_commit_hash(tmp_path):
    m = tmp_path / "MANIFEST.yaml"
    m.write_text(
        "datasets:\n  toy:\n    repo: a/b\n    revision: main\n    split: test\n    license: x\n"
        "    files:\n      - {path: f, size: 1, sha256: abc}\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="40-character"):
        fetch.load_manifest(m)


def test_repository_manifest_is_valid():
    specs = fetch.load_manifest(common.MANIFEST_PATH)
    assert {"cord", "sroie", "greek_lines"} <= set(specs)
    for spec in specs.values():
        assert spec.files
        for f in spec.files:
            assert len(f.sha256) == 64 and f.size > 0


def test_image_extension():
    assert image_extension(PNG) == "png"
    assert image_extension(JPG) == "jpg"
    with pytest.raises(ValueError):
        image_extension(b"GIF89a")


def test_write_and_load_roundtrip(tmp_path):
    out = tmp_path / "processed" / "toy"
    recs = [
        RawRecord("a1", JPG, {"total": 12.5}, {"split": "test"}),
        RawRecord("a2", PNG, {"text": "ΣΥΝΟΛΟ"}),
    ]
    n = write_processed(out, recs, {"name": "toy", "revision": "abc"})
    assert n == 2
    info = json.loads((out / "INFO.json").read_text(encoding="utf-8"))
    assert info["samples"] == 2

    samples = load("toy", data_root=tmp_path)
    assert [s.id for s in samples] == ["a1", "a2"]
    assert samples[0].image.read_bytes() == JPG
    assert samples[1].gold == {"text": "ΣΥΝΟΛΟ"}
    assert load("toy", data_root=tmp_path, limit=1)[0].id == "a1"


def test_write_replaces_previous_version(tmp_path):
    out = tmp_path / "processed" / "toy"
    write_processed(out, [RawRecord("old", PNG, {})], {"name": "toy"})
    write_processed(out, [RawRecord("new", PNG, {})], {"name": "toy"})
    assert [s.id for s in load("toy", data_root=tmp_path)] == ["new"]
    assert not (out / "images" / "old.png").exists()


def test_duplicate_ids_are_rejected(tmp_path):
    with pytest.raises(ValueError, match="duplicate"):
        write_processed(tmp_path / "toy", [RawRecord("x", PNG, {}), RawRecord("x", PNG, {})], {})


def test_missing_dataset_has_helpful_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="fetch_data.py --only nope"):
        load("nope", data_root=tmp_path)
