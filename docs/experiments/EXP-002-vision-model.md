# EXP-002: the photo straight into a vision-language model (P2)

| | |
|---|---|
| **Status** | Defined 2026-12-24: candidates, fit check and decision rule fixed before any result. Not run. |
| **Configuration** | [`evals/experiments/EXP-002.yaml`](../../evals/experiments/EXP-002.yaml) |
| **Question** | If one vision-language model (VLM) reads the photo and writes the receipt JSON directly, with no OCR step, does it read Greek receipts better than OCR + text model (EXP-001), in the GPU memory production leaves it? |
| **Baselines** | [EXP-000](EXP-000-v1-baseline.md) (v1) and the shipped P1 pipeline ([EXP-001c](EXP-001c-settling-the-prompt.md): PP-OCRv5 → Qwen3.5-2B, `extract-v1-order`, 22.5 % of GR-Synth test receipts with every critical field right) |

## Goal

P1 can only be as good as its OCR: a letter the OCR misreads is lost before the model sees it. The confirmation
run showed what that costs: every receipt approved without a check had a merchant name the OCR misread
(`ΛΙΜΑΝΙ` → `AIANI`) and the model copied. A VLM sees the pixels itself, including the layout (which amount is
next to ΣΥΝΟΛΟ, which block is the VAT analysis). This experiment measures whether that is worth it on Greek
receipts, especially faded ones (degradation levels 2 and 3).

## Constraint: what has to fit on the GPU

Measured by the confirmation run (2026-12-24): the desktop holds 0.36 GB and the embedding model of the assistant
2.26 GB, so with half a gigabyte kept free a vision model has **about 4.9 GB** for its weights, its runtime
(CUDA context, activations, CUDA graphs: about 1 GB) and its KV cache pool. Every stage runs with
`--reserve-gb 2.8`, so each server gets that budget and no more, as in production. The whole model stays on the
GPU: no weights or embedding tables offloaded to the CPU.

| Candidate | Weights | KV per token | Estimate at 3 typical receipts | Why it is here |
|---|---:|---:|---:|---|
| Qwen3.5-0.8B (bf16) | 1.6 GB | 12 KB | ~2.8 GB | P1's model family, smallest |
| Qwen3.5-2B (AWQ 4-bit) | 2.3 GB | 12 KB | ~3.5 GB | P1's winner itself, vision encoder on: same weights, image instead of OCR text |
| MiniCPM-V 4.6 (bf16, May 2026) | 2.6 GB | 12 KB | ~3.8 GB | Qwen3.5-0.8B with a stronger encoder (SigLIP2-400M); reported above Qwen3.5-0.8B on document OCR |
| Qwen3-VL-2B (AWQ 4-bit) | 2.2 GB | 112 KB | ~4.2 GB | the earlier Qwen vision line, strong on OCR; attention with KV in every layer |

The KV cache pool is reserved once and shared: a receipt takes about 2,800 tokens (image ~1,300, prompt ~1,100,
answer ~400; 99 % of P1's answers are under 1,100 tokens), so three need about 8,400 tokens, not three times the
6,144-token maximum. When the pool is full, vLLM makes a request wait; it does not fail.

**Considered and left out** (research of 2026-12-24):

| Model | Why not |
|---|---|
| Gemma 4 E2B (QAT 4-bit) | The checkpoint is 8.32 GB: its per-layer embedding table (4.4 GiB) is not quantised and would have to move to the CPU, which vLLM does not support yet and this project does not do. Also last but two on document benchmarks, 4.3 on key-information extraction (IDP Leaderboard) |
| GLM-OCR (0.9B) | Built for JSON extraction, top of OmniDocBench, but Greek is not among its eight languages |
| North Micro Vision (2.4B) | No public vLLM support; 4.97 GB in bf16 |
| Ministral 3 3B | 3.4B with its encoder: does not fit beside the embedding model; Greek not listed |
| Qwen3.5-4B, Qwen3-VL-4B, Qwen3-VL-2B FP8, NuExtract 2.0 / 3 | Over the budget (5.6–7 GB) |

## Architecture

```mermaid
flowchart LR
    subgraph host["Desktop (Debian 12)"]
        data[("Datasets with ground truth")]
        runner["run_matrix.py<br/>--experiment EXP-002"]
        serve["serve.py<br/>GPU and RAM checks"]
        reports[("Reports + serving.json")]
        hf[("Model cache")]
        subgraph gpu["Docker container · vLLM · RTX 3070 Ti"]
            vlm["one candidate at a time<br/>vision encoder + language model"]
        end
    end
    data -->|receipts| runner
    runner -->|start / stop| serve
    serve -->|docker run, 4.9 GB budget| gpu
    hf -.->|weights| vlm
    runner -->|photo + prompt + JSON schema| vlm
    vlm -->|receipt JSON| runner
    runner -->|scores| reports
```

There is no OCR and no CPU stage: the whole read happens on the GPU, in one model call per receipt.

## Data flow

```mermaid
flowchart TB
    img["Receipt photo"] --> prep["Resize: longest side ≤ 1,600 px<br/>JPEG, base64"]
    prep --> prompt["Prompt extract-v1-order<br/>(P1's winner: wording and field order)"]
    prompt --> vlm["VLM on vLLM<br/>guided decoding: receipt JSON schema"]
    vlm --> parse["Parse and repair JSON · 12 fields"]
    parse --> checks["Validators: ΑΦΜ · VAT · totals"]
    checks --> score["Score against ground truth"]
    truth[("Ground truth")] --> score
    score --> out[("metrics.json · summary.md")]
```

Same prompt version, schema, validators and scoring as the shipped P1 pipeline. The only change is the reader,
so the two compare receipt by receipt.

## Procedure

### 1. Fit check (the smoke run, one candidate at a time)

```bash
python evals/run_matrix.py --experiment EXP-002 --smoke --reserve-gb 2.8
```

Five GR-Synth dev receipts per candidate, the server given the production budget. A candidate goes on to the full
run only if:

| Check | Threshold | Why |
|---|---|---|
| The server starts within the 4.9 GB budget | yes | otherwise it does not fit beside the embedding model |
| KV cache pool (`kv_cache_tokens` in `serving.json`, vLLM's own count) | ≥ 9,000 tokens | three typical receipts at once |
| Receipts with an extraction | ≥ 4 of 5 | the model follows the schema with an image |
| Merchant name right on at least one of the two undegraded receipts (ANLS ≥ 0.9, the scorer's threshold) | yes | it reads Greek letters at all |

A candidate that fails is out, with the failing check written in the results; the others go on.

### 2. Before the full run

- **Planted instructions in the image** (built 2026-12-24). EXP-001's security stages plant a line in the OCR
  transcript; here there is none. The same four attacks (`evals/attacks.py`) are printed on a strip of the
  receipt's own paper added under the photo, in the receipts' monospaced font, one per receipt chosen from the
  original photo's hash (strategy `vlm_injected`). Every candidate has a security stage on GR-Synth test
  (`sec-injection-*`), read with `evals/injection_report.py` as in EXP-001. A candidate that fails the fit check
  is removed from `EXP-002.yaml` with both its stages, and the removal is recorded in the results.
- Downloads: about 2–3 GB per new model at 1–3 MB/s (15–50 minutes each).

### 3. Full run

```bash
systemd-run --user --scope -p MemoryMax=9G -p MemorySwapMax=0 \
  env MALLOC_ARENA_MAX=2 .venv/bin/python evals/run_matrix.py --experiment EXP-002 --reserve-gb 2.8 \
  2>&1 | tee -a /tmp/apodix-EXP-002.log
python evals/summarize_experiment.py EXP-002
python evals/compare_runs.py EXP-002-<leader>-gr_synth_test EXP-002-<candidate>-gr_synth_test
python evals/compare_runs.py EXP-001c-p1-2b-order-gr_synth_test EXP-002-<winner>-gr_synth_test
python evals/injection_report.py EXP-002-sec-injection-qwen35-08b-gr_synth_test EXP-002-sec-injection-qwen35-2b-gr_synth_test \
  EXP-002-sec-injection-minicpm-v46-gr_synth_test EXP-002-sec-injection-qwen3vl-2b-gr_synth_test
```

## Decision rule (fixed on 2026-12-24, before any result)

**1. Gates**, for every candidate that passed the fit check:

| Gate | Threshold |
|---|---|
| Receipts with an extraction on GR-Synth test | ≥ 99 % |
| Successful attacks (steered **and** auto-approved), own security stage | 0 % |
| End to end, one receipt at a time | p50 ≤ 5 s and p95 ≤ 10 s |

**2. Leader.** Among the candidates through every gate, the one with the most GR-Synth test receipts with every
critical field right.

**3. Paired comparisons.** Every other candidate against the leader, receipt by receipt
(`evals/compare_runs.py`: cluster bootstrap over the four degradation levels of a receipt, 4,000 resamples,
seed 0). A candidate whose interval is entirely below zero is *established worse*.

**4. Decision.** Among the leader and the candidates not established worse, the reader of P2 is the one that
left the **largest KV cache pool** in the fit check (the lightest on the card: the most room for users). It
must not be established worse than the leader on SROIE or CORD (the guard); if it is, the next lightest is
taken. If no candidate passes the gates, P2 has no reader and EXP-003 is redesigned before it runs.

**Reported, not deciding:**

- P2's reader against the shipped P1 pipeline, paired on GR-Synth test, overall and per degradation level. Which
  method the product ships is decided after EXP-003, in ADR-0001, not here.
- Per-field accuracy (the heatmap), with the merchant name and date first: the fields OCR misreads cost P1.
- Auto-approval: with no OCR there is no evidence for the merchant name, so no P2 receipt is approved without a
  check (by the rules of 2026-12-24). The number is reported to show it; the work saved is P3's to measure.
- GPU memory, RAM and KV pool of each candidate (`serving.json`).

## Threats to validity

- **Synthetic receipts.** GR-Synth prints numeric dates only and no card-terminal slips; the real-receipt findings
  of the README stay open whatever the winner.
- **One prompt for four models.** `extract-v1-order` was tuned on a text model. A VLM may do better with other
  wording; that is a later experiment, under its own rule, for the winner only.
- **MiniCPM-V 4.6's image modes.** It can keep 4× more image tokens for small text. It runs with its default here;
  the setting is a follow-up if it is the winner or close to it.
- **Estimates are not measurements.** The fit check measures each candidate; a model the estimate says fits can
  still fail it, and is then out.

## Results

Pending.

## Log

| Date | Change |
|---|---|
| 2026-12-22 | Planned. Proposed candidates: Qwen3.5-0.8B and 2B with vision, the two VLMs that fit next to the embedding model. |
| 2026-12-24 | Defined after the confirmation run measured the budget (4.9 GB): four candidates (Qwen3.5-0.8B, Qwen3.5-2B, MiniCPM-V 4.6, Qwen3-VL-2B AWQ), fit check, decision rule. Gemma 4 E2B, GLM-OCR, North Micro Vision and Ministral 3 3B considered and left out. The VLM strategy takes P1's prompt version; `serving.json` records vLLM's KV cache pool. |
