#!/usr/bin/env python3
"""Start and stop one vLLM model server at a time, without starving the desktop.

    scripts/serve.sh list                 profiles and what they need
    scripts/serve.sh start qwen35-4b      stop whatever runs, check memory, start, wait until ready
    scripts/serve.sh status               container state and GPU memory
    scripts/serve.sh stop

Safety rules, all enforced here rather than left to whoever runs it:
* one model at a time: the container has a fixed name and is replaced, never doubled;
* GPU memory: free memory is measured first, a reserve stays free for the desktop
  (displays on the NVIDIA card need it), and vLLM is told to use only what is left;
  below the profile's minimum the server is not started at all;
* system memory: the container gets a hard RAM limit and no swap, so a runaway process
  is killed inside the container instead of freezing the machine, and it is not started
  unless that limit plus a margin is free; CPU cores are capped too;
* the server listens on 127.0.0.1 only and runs as the desktop user, not root.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ROOT / "docker" / "vllm" / "profiles.yaml"
CONTAINER = "apodix-vllm"
PORT = int(os.environ.get("APODIX_VLLM_PORT", "8001"))
HF_CACHE = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))

# GPU memory left free. 0.5 GB once the monitors are on the motherboard (the desktop then uses
# ~4 MB of the NVIDIA card); set APODIX_GPU_RESERVE_GB=1.2 if they are plugged into the NVIDIA card.
DEFAULT_RESERVE_GB = float(os.environ.get("APODIX_GPU_RESERVE_GB", "0.5"))
MAX_UTILIZATION = 0.92  # never hand vLLM more than this share of the card


def load_profiles() -> dict[str, Any]:
    return yaml.safe_load(PROFILES.read_text(encoding="utf-8"))


def profile(name: str) -> dict[str, Any]:
    cfg = load_profiles()
    if name not in cfg["profiles"]:
        raise SystemExit(f"unknown profile {name!r}; known: {', '.join(cfg['profiles'])}")
    d = cfg["defaults"]
    p = {"max_model_len": d["max_model_len"], "max_num_seqs": d["max_num_seqs"], "ram_gb": d["ram_gb"],
         **cfg["profiles"][name]}
    p["args"] = list(cfg["defaults"].get("args", [])) + list(cfg["profiles"][name].get("args", []))
    p["image"] = cfg["image"]
    p["name"] = name
    return p


# ── GPU memory ───────────────────────────────────────────────────────────────

def gpu_memory_gb() -> tuple[float, float]:
    """(total, free) of GPU 0 in GB, from nvidia-smi."""
    if shutil.which("nvidia-smi") is None:
        raise SystemExit("nvidia-smi not found: the NVIDIA driver is not installed or not loaded")
    out = subprocess.run(["nvidia-smi", "--query-gpu=memory.total,memory.free", "--format=csv,noheader,nounits",
                          "--id=0"], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"nvidia-smi failed (driver not loaded? reboot after installing it):\n{out.stderr.strip()}")
    total, free = (float(x) / 1024 for x in out.stdout.strip().split(","))
    return total, free


def gpu_processes() -> str:
    """Programs holding GPU memory, graphics (G: the desktop, browsers) and compute (C) alike."""
    table = subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout
    rows = [line.strip(" |") for line in table.splitlines() if "MiB" in line and (" G " in line or " C " in line)]
    return "\n".join(rows) or "(none listed)"


def plan_memory(need_gb: float, total_gb: float, free_gb: float, reserve_gb: float) -> float:
    """The --gpu-memory-utilization to pass, or SystemExit with what to do about it."""
    usable = min(free_gb - reserve_gb, MAX_UTILIZATION * total_gb)
    if usable < need_gb:
        raise SystemExit(
            f"Not starting: this profile needs {need_gb:.1f} GB of GPU memory, but only {free_gb:.1f} GB of "
            f"{total_gb:.1f} GB is free and {reserve_gb:.1f} GB stays reserved for the desktop.\n"
            "  - close programs that use the GPU (browsers with hardware acceleration, games, other models);\n"
            "  - or connect the monitors to the motherboard so the NVIDIA card is free (see docs);\n"
            "  - or pick a smaller profile (scripts/serve.sh list).\n"
            f"Programs on the GPU now:\n{gpu_processes()}")
    return round(usable / total_gb, 3)


# ── Docker ───────────────────────────────────────────────────────────────────

def docker(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    if shutil.which("docker") is None:
        raise SystemExit("docker not found")
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=check)


def running() -> bool:
    out = docker("inspect", "-f", "{{.State.Running}}", CONTAINER, check=False)
    return out.returncode == 0 and out.stdout.strip() == "true"


def stop(quiet: bool = False) -> None:
    if docker("inspect", CONTAINER, check=False).returncode != 0:
        if not quiet:
            print("nothing running")
        return
    print(f"stopping {CONTAINER} ...", file=sys.stderr)
    docker("stop", "-t", "30", CONTAINER, check=False)
    docker("rm", "-f", CONTAINER, check=False)
    # Give the driver a moment to release the memory before anything measures it again.
    for _ in range(20):
        if docker("inspect", CONTAINER, check=False).returncode != 0:
            break
        time.sleep(0.5)
    time.sleep(2)


def docker_command(p: dict[str, Any], utilization: float, ram_gb: float, cpus: int) -> list[str]:
    return [
        "run", "-d", "--name", CONTAINER, "--gpus", "device=0",
        "-p", f"127.0.0.1:{PORT}:8000",
        "--memory", f"{round(ram_gb * 1024)}m", "--memory-swap", f"{round(ram_gb * 1024)}m",  # equal: no swap
        "--cpus", str(cpus), "--shm-size", "2g",
        # Run as the desktop user, so downloaded models in the shared cache are not owned by root.
        "--user", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp", "-e", "HF_HOME=/hf",
        "-v", f"{HF_CACHE}:/hf",
        p["image"],
        "--model", p["model"], "--revision", p["revision"], "--served-model-name", p["name"],
        "--host", "0.0.0.0", "--port", "8000",
        "--gpu-memory-utilization", str(utilization),
        "--max-model-len", str(p["max_model_len"]), "--max-num-seqs", str(p["max_num_seqs"]),
        *p["args"],
    ]


RAM_MARGIN_GB = 1.0  # what the desktop keeps on top of the container's limit (8 GB of swap behind it)
MIN_RAM_GB = 4.0  # below this vLLM cannot even start
CGROUP_ROOT = Path("/sys/fs/cgroup")


def ram_available_gb(meminfo: Path = Path("/proc/meminfo")) -> float:
    for line in meminfo.read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) / 1024**2
    raise SystemExit("cannot read MemAvailable from /proc/meminfo")


def plan_ram(profile_gb: float, available_gb: float) -> float:
    """The container's hard RAM limit: the profile's limit, lowered to what is free now minus a
    margin for the desktop. The limit is what protects the desktop: if vLLM needs more, the kernel
    kills the container (reported as out of memory), never a desktop program. Refuses only when
    not even MIN_RAM_GB is free."""
    limit = min(float(profile_gb), (available_gb - RAM_MARGIN_GB) // 0.25 * 0.25)
    if limit < MIN_RAM_GB:
        raise SystemExit(
            f"Not starting: only {available_gb:.1f} GB of RAM is available; the server needs at least "
            f"{MIN_RAM_GB:.0f} GB plus {RAM_MARGIN_GB:.0f} GB left for the desktop. Close some programs and retry.")
    return limit


def _cgroup_file(container_id: str, name: str, root: Path = CGROUP_ROOT) -> Path | None:
    """The container's cgroup v2 file (systemd driver: system.slice/docker-<id>.scope)."""
    for candidate in (root / "system.slice" / f"docker-{container_id}.scope" / name,
                      root / "docker" / container_id / name):
        if candidate.exists():
            return candidate
    return None


_KV_TOKENS_RE = re.compile(r"GPU KV cache size:\s*([\d,]+)\s*tokens")
_KV_CONCURRENCY_RE = re.compile(r"Maximum concurrency for\s*([\d,]+)\s*tokens per request:\s*([\d.]+)x")


def kv_capacity(log: str) -> dict[str, Any]:
    """The KV cache pool vLLM reserved, from its start-up log: how many tokens fit, and how many requests of
    the maximum length at once. The pool is shared, so typical receipts (about half the maximum) fit more."""
    out: dict[str, Any] = {"kv_cache_tokens": None, "kv_max_concurrency": None}
    if m := _KV_TOKENS_RE.findall(log):
        out["kv_cache_tokens"] = int(m[-1].replace(",", ""))
    if m := _KV_CONCURRENCY_RE.findall(log):
        out["kv_max_concurrency"] = float(m[-1][1])
    return out


def resource_peaks(root: Path = CGROUP_ROOT) -> dict[str, Any]:
    """What the running server really used: peak RAM of its container (the kernel's own record),
    GPU memory in use (vLLM allocates its share up front, so in use is the peak) and its KV cache pool.
    Best effort: missing numbers are None, never an error."""
    out: dict[str, Any] = {"ram_peak_gb": None, "ram_limit_gb": None, "gpu_used_gb": None}
    logs = docker("logs", CONTAINER, check=False)
    out |= kv_capacity((getattr(logs, "stdout", "") or "") + (getattr(logs, "stderr", "") or ""))
    cid = docker("inspect", "-f", "{{.Id}}", CONTAINER, check=False).stdout.strip()
    for key, name in (("ram_peak_gb", "memory.peak"), ("ram_limit_gb", "memory.max")):
        f = _cgroup_file(cid, name, root) if cid else None
        text = f.read_text().strip() if f else ""
        if text.isdigit():
            out[key] = round(int(text) / 1024**3, 2)
    try:
        total, free = gpu_memory_gb()
        out["gpu_used_gb"] = round(total - free, 2)
    except SystemExit:
        pass
    return out


def ensure_image(image: str) -> None:
    """Pull the server image in the open the first time: `docker run` would pull it silently
    (several GB), and a start that prints nothing for many minutes looks like a hang."""
    if docker("image", "inspect", image, check=False).returncode == 0:
        return
    print(f"downloading {image} (first time only, several GB; progress below) ...", file=sys.stderr)
    if subprocess.run(["docker", "pull", image]).returncode != 0:
        raise SystemExit(f"docker pull {image} failed")


def out_of_memory() -> bool:
    """Whether the kernel killed the server for reaching its RAM limit."""
    return docker("inspect", "-f", "{{.State.OOMKilled}}", CONTAINER, check=False).stdout.strip() == "true"


def wait_ready(timeout_s: float) -> None:
    """Poll /health until it answers. Fail fast if the container dies (e.g. out of memory)."""
    url = f"http://127.0.0.1:{PORT}/health"
    t0 = time.monotonic()
    last = 0.0
    while time.monotonic() - t0 < timeout_s:
        if not running():
            logs = docker("logs", "--tail", "40", CONTAINER, check=False)
            oom = out_of_memory()
            stop(quiet=True)
            if oom:
                raise SystemExit("the server ran out of its RAM limit while starting and was stopped (the desktop "
                                 "was not affected). Close some programs, or raise the profile's ram_gb.")
            raise SystemExit(f"the server stopped while starting. Last log lines:\n{logs.stdout}{logs.stderr}")
        try:
            with urllib.request.urlopen(url, timeout=3) as r:
                if r.status == 200:
                    print(f"ready after {time.monotonic() - t0:.0f} s: http://127.0.0.1:{PORT}/v1", file=sys.stderr)
                    return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            pass
        if time.monotonic() - last > 30:
            tail = docker("logs", "--tail", "1", CONTAINER, check=False)
            print(f"  waiting ({time.monotonic() - t0:.0f} s): {(tail.stdout or tail.stderr).strip()[:150]}",
                  file=sys.stderr)
            last = time.monotonic()
        time.sleep(3)
    stop(quiet=True)
    raise SystemExit(f"the server was not ready after {timeout_s:.0f} s and was stopped")


def start(name: str, reserve_gb: float, ram_gb: float | None = None, timeout_s: float = 1800,
          dry_run: bool = False) -> dict[str, Any]:
    p = profile(name)
    if not dry_run:
        stop(quiet=True)  # one model at a time
    total, free = gpu_memory_gb() if not dry_run else (8.0, 7.8)
    utilization = plan_memory(p["vram_gb"], total, free, reserve_gb)
    ram_gb = plan_ram(ram_gb or p["ram_gb"], ram_available_gb() if not dry_run else 16.0)
    cpus = max(2, min(8, (os.cpu_count() or 4) - 4))  # the server mostly waits on the GPU
    cmd = docker_command(p, utilization, ram_gb, cpus)
    print(f"{name}: {p['model']}@{p['revision'][:10]}, GPU {free:.1f}/{total:.1f} GB free, "
          f"vLLM gets {utilization * total:.1f} GB, RAM limit {ram_gb:.2f} GB, {cpus} CPUs", file=sys.stderr)
    if dry_run:
        print("docker " + " ".join(cmd))
        return p
    HF_CACHE.mkdir(parents=True, exist_ok=True)
    ensure_image(p["image"])
    out = docker(*cmd, check=False)
    if out.returncode != 0:
        hint = ("\nIs the NVIDIA Container Toolkit installed and docker restarted?"
                if "gpu" in out.stderr.lower() or "nvidia" in out.stderr.lower() else "")
        raise SystemExit(f"docker run failed:\n{out.stderr.strip()}{hint}")
    wait_ready(timeout_s)
    return p


def status() -> None:
    print(f"{CONTAINER}: {'running' if running() else 'not running'}")
    try:
        total, free = gpu_memory_gb()
        print(f"GPU memory: {total - free:.1f} GB used, {free:.1f} GB free of {total:.1f} GB")
        print(gpu_processes())
    except SystemExit as exc:
        print(exc)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start", help="start a profile (stops the running one first)")
    s.add_argument("profile")
    s.add_argument("--reserve-gb", type=float, default=DEFAULT_RESERVE_GB,
                   help="GPU memory left free (default 0.5 or APODIX_GPU_RESERVE_GB; 1.2 with monitors on the GPU)")
    s.add_argument("--ram-gb", type=float, help="most RAM the container may get (default: the profile's ram_gb)")
    s.add_argument("--timeout", type=float, default=1800, help="seconds to wait (the first start downloads the model)")
    s.add_argument("--dry-run", action="store_true", help="print the docker command, start nothing")
    sub.add_parser("stop")
    sub.add_parser("status")
    sub.add_parser("list")
    args = ap.parse_args(argv)

    if args.cmd == "start":
        start(args.profile, args.reserve_gb, args.ram_gb, args.timeout, args.dry_run)
    elif args.cmd == "stop":
        stop()
    elif args.cmd == "status":
        status()
    else:
        cfg = load_profiles()
        print(json.dumps({n: {"model": p["model"], "vram_gb": p["vram_gb"], "ram_gb": profile(n)["ram_gb"]}
                          for n, p in cfg["profiles"].items()},
                         indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
