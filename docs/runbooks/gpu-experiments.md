# Running the experiments on the GPU

How to run the experiments (one file each in `evals/experiments/`: EXP-001 = P1, OCR then a text model; EXP-002 = P2, vision model; EXP-003 = P3, vision model with OCR cross-check, each set up after the previous one's results) on one desktop with an 8 GB NVIDIA card,
without freezing it. Everything below runs outside any sandbox, as the normal desktop user.

## 1. One-time setup

| What | Why | Check |
|---|---|---|
| NVIDIA driver R595 (595.112.13 or newer in that branch): NVIDIA CUDA repo, `nvidia-driver-pinning-595`, then `nvidia-open` | the vLLM 0.35 image is built on CUDA 13.2, which NVIDIA pairs with R595 (R580 would run it only through minor-version compatibility); 595.112.13 fixes CVE-2026-65152 | `nvidia-smi` shows driver 595.x and CUDA 13.2 |
| NVIDIA Container Toolkit, then `sudo systemctl restart docker` | lets Docker containers use the GPU | `docker run --rm --gpus all ubuntu nvidia-smi` |
| Monitors on the motherboard outputs (iGPU) | the desktop then uses no NVIDIA memory, and the large profiles fit | `nvidia-smi` lists no `Xorg` / `gnome-shell` process |
| `pip install -r requirements-ocr.txt --extra-index-url https://download.pytorch.org/whl/cpu` | the CPU Greek line recogniser (`greek_ocr`) | `python -c "import greekocr"` |
| `pip uninstall -y onnxruntime` then `pip install "onnxruntime-gpu[cuda,cudnn]==1.32.0" rapidocr==3.10.1` | the GPU OCR engine `ppocr_el` (PP-OCRv5 Greek); CUDA 13 and cuDNN come as pip packages inside the venv | `python -c "import onnxruntime as o; print(o.get_available_providers())"` lists `CUDAExecutionProvider` |
| `pip install torch==2.16.0 --index-url https://download.pytorch.org/whl/cu132` | `greek_ocr` on the GPU (stage `ocr-greek_ocr_gpu`); replaces the CPU build, CUDA 13.2 libraries go into the venv | `python -c "import torch; print(torch.cuda.is_available())"` prints `True` |
| Datasets: `scripts/fetch_data.py` and `scripts/generate_gr_synth.py` | inputs | `data/processed/*`, `data/synthetic/*` exist |

## 2. Safety built into the scripts

- **One model at a time.** `scripts/serve.sh start` stops the running server first; the experiment runner stops it after every stage, also on errors and Ctrl+C.
- **GPU memory.** Free memory is measured first; 0.5 GB stays free (`--reserve-gb` or `APODIX_GPU_RESERVE_GB`; use 1.2 if the monitors are plugged into the NVIDIA card). A profile that does not fit is not started.
- **Host memory.** The container's RAM limit is the profile's `ram_gb`, lowered to what is available now minus 1 GB for the desktop; the server is not started below 4 GB. If vLLM needs more than its limit, the kernel kills the container, never a desktop program, and the stage reports that the server ran out of its RAM limit. Close the browser and the IDE before a long run. Each GPU stage records what its server really used (peak RAM from the container's cgroup, GPU memory) in `serving.json` next to its report: the RAM limits are tuned from these numbers.
- **Failed runs are not finished.** A run where the code crashed on more than 5 % of samples (a dead server, a missing dependency) is rerun next time; a method that answers badly (no OCR text, invalid JSON) has produced a result, scored as wrong, and a stage whose input runs failed (e.g. P1 on `greek_ocr` transcripts) is skipped with the reason.
- **First start.** The vLLM image (several GB) is pulled with visible progress before the server starts.
- **System memory.** The container has a hard RAM limit and no swap (`ram_gb` per profile: 6 GB, 7 for models with more than ~4 GB of weights): a runaway process is killed inside the container, the desktop keeps running. vLLM's processed-image cache is capped at 1 GB (default 4 GB, held twice). It gets at most 8 CPU cores.
- **Evaluation parallelism.** At most CPU count minus two concurrent workers.

## 3. Run

```bash
scripts/serve.sh status                       # GPU memory now
python evals/run_matrix.py --experiment EXP-001 --dry-run   # the plan
python evals/run_matrix.py --experiment EXP-001 --smoke     # 5 receipts per stage: checks every server and
                                                            # strategy (mostly first-time model downloads)
python evals/run_matrix.py --experiment EXP-001             # everything, unattended; rerun to resume
python evals/summarize_experiment.py EXP-001                # the results tables, from the reports
```

One server by hand, for a quick look:

```bash
scripts/serve.sh start qwen35-4b
python evals/run_eval.py --strategy vlm --dataset gr_synth_dev --limit 10 --workers 4 --param model=qwen35-4b
scripts/serve.sh stop
```

A full run takes hours. Start it in a terminal of its own (not inside the editor, whose closing would
stop it), inside a memory limit of its own, and keep a log:

```bash
systemd-run --user --scope -p MemoryMax=9G -p MemorySwapMax=0 \
  env MALLOC_ARENA_MAX=2 .venv/bin/python evals/run_matrix.py --experiment EXP-001 2>&1 | tee -a /tmp/apodix-EXP-001.log
```

If a stage ever needs more than 9 GB, the kernel stops the run alone, not the editor or the desktop
(EXP-001 log, 2026-12-23). The run resumes where it stopped: finished stages are not run again.
Stop it only between datasets: a dataset's results are written when it ends, so one stopped halfway
starts over.

While a dataset runs, a progress line appears at most every 30 s:

```
   … greek_ocr · sroie  125/347 · 3.5 s/receipt · ~13 min left · RAM 2.1 GB · 0 errors
```

With several workers the rate is receipts per second of wall time, not one receipt's latency; the
latency numbers in the reports come from the one-user probe.

## 4. Check the live system first

Before a long run, the live tests check the real system on the GPU in about three minutes: the GPU OCR
reads a Greek receipt inside its memory budget, the OCR and a text-model server share the card while one
receipt goes through the whole P1 pipeline, text planted on the receipt fails to steer the model, and the
server stays inside its RAM limit.

```bash
APODIX_LIVE=1 .venv/bin/python -m pytest -m live evals/tests/test_live.py -v
```

Without `APODIX_LIVE=1` (as in CI) they are skipped. The other test layers run everywhere: unit and
integration tests with a fake model, property-based tests (Hypothesis) on the code that sees raw OCR text
and model output, and integrity tests (every downloaded file matches `data/MANIFEST.yaml`, every model is
pinned to a commit).

## 5. If something goes wrong

| Symptom | Cause and fix |
|---|---|
| `Not starting: this profile needs …` | Not enough free GPU memory. Close GPU-heavy programs, move the monitors to the motherboard, or skip the profile with `--only`. |
| `Not starting: only … GB of RAM is available` | Less than 5 GB free. Close programs. |
| `the server ran out of its RAM limit` | The limit was lowered to what was free and vLLM needed more. Close programs and rerun the stage. |
| `docker run failed … gpu` | Container Toolkit missing, or Docker not restarted after installing it. |
| `the server stopped while starting` | Usually out of GPU memory during start-up; the last log lines are printed. Lower `max_model_len` in `docker/vllm/profiles.yaml`. |
| A stage `FAILED` | The runner records it and continues; rerun it with `--experiment EXP-00N --only <stage>`. |
