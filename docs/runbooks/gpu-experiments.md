# Running the experiment matrix on the GPU

How to run EXP-001 (every pipeline on the same data) on one desktop with an 8 GB NVIDIA card,
without freezing it. Everything below runs outside any sandbox, as the normal desktop user.

## 1. One-time setup

| What | Why | Check |
|---|---|---|
| NVIDIA driver 580 or newer | vLLM 0.35 images are built on CUDA 13 | `nvidia-smi` shows the card and driver ≥ 580 |
| NVIDIA Container Toolkit, then `sudo systemctl restart docker` | lets Docker containers use the GPU | `docker run --rm --gpus all ubuntu nvidia-smi` |
| Monitors on the motherboard outputs (iGPU) | the desktop then uses no NVIDIA memory, and the large profiles fit | `nvidia-smi` lists no `Xorg` / `gnome-shell` process |
| `pip install -r requirements-ocr.txt --extra-index-url https://download.pytorch.org/whl/cpu` | the CPU Greek line recogniser (`greek_ocr`) | `python -c "import greekocr"` |
| Datasets: `scripts/fetch_data.py` and `scripts/generate_gr_synth.py` | inputs | `data/processed/*`, `data/synthetic/*` exist |

## 2. Safety built into the scripts

- **One model at a time.** `scripts/serve.sh start` stops the running server first; the matrix stops it after every stage, also on errors and Ctrl+C.
- **GPU memory.** Free memory is measured first; 1.2 GB stays free for the desktop (`--reserve-gb`, use 0.3 once the monitors are on the motherboard). A profile that does not fit is not started.
- **System memory.** The container has a hard 7 GB RAM limit and no swap: a runaway process is killed inside the container, the desktop keeps running. It gets at most 8 CPU cores.
- **Evaluation parallelism.** At most CPU count minus two concurrent workers.

## 3. Run

```bash
scripts/serve.sh status                       # GPU memory now
python evals/run_matrix.py --dry-run          # the plan
python evals/run_matrix.py --smoke            # 5 receipts per stage: checks every server and strategy (~30 min,
                                              # mostly first-time model downloads)
python evals/run_matrix.py                    # the full matrix, unattended; rerun the same command to resume
```

One server by hand, for a quick look:

```bash
scripts/serve.sh start qwen35-4b
python evals/run_eval.py --strategy vlm --dataset gr_synth_dev --limit 10 --workers 4 --param model=qwen35-4b
scripts/serve.sh stop
```

## 4. If something goes wrong

| Symptom | Cause and fix |
|---|---|
| `Not starting: this profile needs …` | Not enough free GPU memory. Close GPU-heavy programs, move the monitors to the motherboard, or skip the profile with `--only`. |
| `docker run failed … gpu` | Container Toolkit missing, or Docker not restarted after installing it. |
| `the server stopped while starting` | Usually out of GPU memory during start-up; the last log lines are printed. Lower `max_model_len` in `docker/vllm/profiles.yaml`. |
| A stage `FAILED` | The matrix records it and continues; rerun it with `--only <stage>`. |
