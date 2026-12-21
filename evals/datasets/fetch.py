"""Download dataset files pinned in data/MANIFEST.yaml and verify them.

Files are fetched from the Hugging Face Hub at an exact commit, into
data/raw/<name>/<revision[:12]>/<path>. A download resumes where it stopped
(HTTP Range), and a file only counts as present when its size and sha256 match
the manifest, so a corrupted or tampered file is never used silently.
"""

from __future__ import annotations

import hashlib
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from evals.datasets.common import DATA_ROOT, MANIFEST_PATH

HF_URL = "https://huggingface.co/datasets/{repo}/resolve/{revision}/{path}"
CHUNK = 1 << 20  # 1 MiB


@dataclass(frozen=True)
class FileSpec:
    path: str
    size: int
    sha256: str


@dataclass(frozen=True)
class DatasetSpec:
    name: str
    repo: str
    revision: str
    split: str
    license: str
    files: tuple[FileSpec, ...]

    def local_path(self, f: FileSpec, data_root: Path = DATA_ROOT) -> Path:
        return data_root / "raw" / self.name / self.revision[:12] / f.path

    def url(self, f: FileSpec) -> str:
        return HF_URL.format(repo=self.repo, revision=self.revision, path=f.path)


def load_manifest(path: Path = MANIFEST_PATH) -> dict[str, DatasetSpec]:
    doc: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    specs: dict[str, DatasetSpec] = {}
    for name, d in doc["datasets"].items():
        if len(str(d["revision"])) != 40:
            raise ValueError(f"{name}: revision must be a full 40-character commit hash, got {d['revision']!r}")
        specs[name] = DatasetSpec(
            name=name,
            repo=d["repo"],
            revision=str(d["revision"]),
            split=d["split"],
            license=d["license"],
            files=tuple(FileSpec(path=f["path"], size=int(f["size"]), sha256=f["sha256"]) for f in d["files"]),
        )
    return specs


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(CHUNK):
            h.update(chunk)
    return h.hexdigest()


def is_valid(path: Path, spec: FileSpec) -> bool:
    return path.is_file() and path.stat().st_size == spec.size and sha256_of(path) == spec.sha256


def download(url: str, dest: Path, size: int, *, timeout: float = 60.0) -> None:
    """Stream `url` to `dest`, resuming from `dest.part` if a previous run stopped midway."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    if have > size:  # stale partial file from a different version
        part.unlink()
        have = 0

    req = urllib.request.Request(url, headers={"User-Agent": "apodix-eval-fetch/1"})
    if have:
        req.add_header("Range", f"bytes={have}-")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        if have and resp.status != 206:  # server ignored the range: start over
            have = 0
        mode = "ab" if have else "wb"
        done, last_pct = have, -1
        with part.open(mode) as out:
            while chunk := resp.read(CHUNK):
                out.write(chunk)
                done += len(chunk)
                pct = done * 100 // size if size else 100
                if pct >= last_pct + 10:
                    print(f"    {pct:3d}%  {done / 1e6:7.1f} / {size / 1e6:.1f} MB", file=sys.stderr, flush=True)
                    last_pct = pct
    part.rename(dest)


def fetch(spec: DatasetSpec, data_root: Path = DATA_ROOT) -> list[Path]:
    """Make sure every file of `spec` is present and verified; return their local paths."""
    paths: list[Path] = []
    for f in spec.files:
        local = spec.local_path(f, data_root)
        if is_valid(local, f):
            print(f"  ok      {f.path} (already verified)", file=sys.stderr)
        else:
            if local.exists():
                local.unlink()
            print(f"  fetch   {f.path} ({f.size / 1e6:.1f} MB)", file=sys.stderr)
            download(spec.url(f), local, f.size)
            if not is_valid(local, f):
                bad = local.with_name(local.name + ".bad")
                local.rename(bad)
                raise RuntimeError(f"{spec.name}: {f.path} failed size/sha256 verification (kept as {bad})")
            print(f"  verified sha256 {f.sha256[:16]}…", file=sys.stderr)
        paths.append(local)
    return paths
