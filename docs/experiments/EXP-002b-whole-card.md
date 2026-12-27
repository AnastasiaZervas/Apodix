# EXP-002b: the vision model with the whole card (P2)

| | |
|---|---|
| **Status** | Defined 2026-12-27, after EXP-002's results and before any run of its own. Fit check pending. |
| **Configuration** | [`evals/experiments/EXP-002b.yaml`](../../evals/experiments/EXP-002b.yaml) |
| **Question** | If the vision model gets the whole 8 GB card, does a larger or less compressed model read Greek receipts better than EXP-002's winner? |
| **Baseline** | [EXP-002](EXP-002-vision-model.md)'s winner, Qwen3.5-2B AWQ: 48.0 % of GR-Synth test receipts with every critical field right |

## Goal

EXP-002 kept 2.26 GB of the card for the assistant's embedding model, which ruled out everything above about
4.9 GB. That model only embeds short texts, one when a receipt is saved and one per question, so it moves to the
CPU, served with llama.cpp (which embedding model is EXP-004's question). The vision model, on which the accuracy
depends, gets the card.

## What fits

`serve.py` keeps 0.5 GB free for the desktop, which leaves vLLM about 7.1 GB. About 1.2 GB of it goes to the
runtime.

| Candidate | Weights | Why it is here |
|---|---:|---|
| Qwen3.5-4B (AWQ 4-bit) | 3.8 GiB | twice the winner's size, same family |
| Qwen3.5-2B (bf16) | 4.2 GiB | the winner without compression: shows what 4-bit costs |
| NuExtract3 (W4A16) | 5.1 GiB | Qwen3.5-4B fine-tuned for documents to JSON; tight, the fit check decides |

The 2B AWQ is not run again: more memory does not change the answers of a model that already fits.

**Considered and left out** (checkpoint sizes read from Hugging Face, 2026-12-27):

| Model | Why not |
|---|---|
| Qwen3.5-9B (AWQ 4-bit) | 8.5 GiB, larger than the card. Its llama.cpp build is 5.3 GiB plus 0.9 GiB for the vision encoder and might fit; the harness serves only vLLM today, so it is a follow-up if the 4B shows that size pays |
| Qwen3.5-4B (FP8) | 7.5 GiB |
| Qwen4, Qwen3.8, Qwen3.6 | no small vision models released; the smallest is 27B |
| LightOnOCR-3-4B | writes the page as Markdown, not fields; would need a second model |
| LFM3-VL-2B | Greek is not among its 16 languages; licence is not open source |
| MiniCPM-V 4.7 1B | successor of a model that misread Greek in EXP-002's fit check |

## Procedure

```bash
python evals/run_matrix.py --experiment EXP-002b --smoke     # fit check: 5 receipts per candidate
systemd-run --user --scope -p MemoryMax=9G -p MemorySwapMax=0 \
  env MALLOC_ARENA_MAX=2 .venv/bin/python evals/run_matrix.py --experiment EXP-002b 2>&1 | tee -a /tmp/apodix-EXP-002b.log
```

Datasets, scoring, speed and load probes are EXP-002's, and so is the prompt, except for NuExtract3, which takes a
JSON template instead. The fit check keeps EXP-002's three checks, with the server starting in 7.1 GB.

## Decision rule (fixed on 2026-12-27, before any run)

1. **Gates**, as in EXP-002: an extraction on ≥ 99 % of GR-Synth test receipts; p50 ≤ 5 s and p95 ≤ 10 s for one
   user; no successful attack. The security stage is run for the leader only, before it can replace the baseline.
2. **Leader:** the gated candidate with the most GR-Synth test receipts with every critical field right.
3. **It replaces the 2B AWQ only if** the paired difference on GR-Synth test (`compare_runs.py`) is established
   above zero, and it is not established worse on SROIE or CORD. Otherwise the 2B AWQ stays: it is smaller,
   and it leaves room on the card.

## Threats to validity

- **Defined after seeing EXP-002.** The candidates were chosen knowing the baseline's score on GR-Synth test. The
  rule asks for an established gain for that reason.
- **NuExtract3 differs in two ways**, weights and input format, so a difference has no single cause.

## Results

Pending.

## Log

| Date | Change |
|---|---|
| 2026-12-27 | Defined: the embedding model moves to the CPU; three candidates for the whole card. |
