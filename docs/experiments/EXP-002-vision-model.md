# EXP-002: the photo straight into a vision-language model (P2)

| | |
|---|---|
| **Status** | Defined 2026-12-24. Fit check run 2026-12-25: Qwen3.5-0.8B and Qwen3.5-2B go on, MiniCPM-V 4.6 and Qwen3-VL-2B are out. Decision rule amended the same day, before the full run (see the log). **Done 2026-12-27: Qwen3.5-2B reading the photo wins**, 48.0 % of GR-Synth test receipts with every critical field right (shipped P1: 22.5 %). |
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
| Receipts with an extraction | ≥ 4 of 5 | the model follows the schema with an image |
| Merchant name right on at least one of the two undegraded receipts (ANLS ≥ 0.9, the scorer's threshold) | yes | it reads Greek letters at all |

A candidate that fails is out, with the failing check written in the results; the others go on.

**The KV cache pool is measured, not a check** (changed 2026-12-25, see the log). The question here is which
model reads Greek receipts accurately for one user; how many users it serves at once is reported beside it.
`kv_cache_tokens` and `kv_max_concurrency` in `serving.json` (vLLM's own count) give the users a candidate can
serve at once, with about 9,000 tokens for three typical receipts; a candidate under that is kept and the
limit written in the results. One receipt always fits: vLLM does not start unless the pool holds the longest
request (6,144 tokens), which the first check already covers.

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
python evals/injection_report.py EXP-002-sec-injection-qwen35-08b-gr_synth_test EXP-002-sec-injection-qwen35-2b-gr_synth_test
```

## Decision rule (fixed on 2026-12-24, before any result; amended 2026-12-25, before the full run)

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

**4. Decision.** The reader of P2 is the **leader**, the most accurate candidate, even when others are not
established worse (changed 2026-12-25, see the log). The paired comparisons of step 3 are reported to show how
far ahead it is. The guard: the leader must not be established worse than another gated candidate on SROIE or
CORD; if it is, the next most accurate is taken. If no candidate passes the gates, P2 has no reader and EXP-003
is redesigned before it runs.

**Reported, not deciding:**

- P2's reader against the shipped P1 pipeline, paired on GR-Synth test, overall and per degradation level. Which
  method the product ships is decided after EXP-003, in ADR-0001, not here.
- Per-field accuracy (the heatmap), with the merchant name and date first: the fields OCR misreads cost P1.
- Auto-approval: with no OCR there is no evidence for the merchant name, so no P2 receipt is approved without a
  check (by the rules of 2026-12-24). The number is reported to show it; the work saved is P3's to measure.
- GPU memory, RAM and KV pool of each candidate (`serving.json`).
- **Several users at once** (the load probe, added 2026-12-25): the latency probe's 40 receipts sent again by
  2 and by 3 users together, each waiting for its answer before the next (`…-load2`, `…-load3`). Per candidate:
  p50 and p95 of what one user waits for, throughput and errors, beside the KV pool, in the table
  `summarize_experiment.py` makes. Against the one-user limits (p50 ≤ 5 s, p95 ≤ 10 s) for reference only: a
  candidate slow with three users is reported as such, not dropped.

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

### Fit check (2026-12-25)

Five GR-Synth dev receipts per candidate, `--reserve-gb 2.8` (vLLM gets 4.8 GB), measured by
`run_matrix.py --smoke`. The smoke reports are not tracked, so the numbers are copied here. With five receipts
only the checks mean anything; accuracy is for the full run.

| Candidate | Starts in the budget | Extractions | Merchant name, undegraded (ANLS) | GPU (GB) | KV pool (tokens / longest requests) | One user p50 (s) | Planted lines that steered it | Result |
|---|---|---:|---|---:|---:|---:|---:|---|
| Qwen3.5-0.8B | yes, 107 s | 5 / 5 | 1.00, 0.92 | 4.22 | 74,649 / 12.2 | 2.02 | 1 of 5, not auto-approved | **goes on** |
| Qwen3.5-2B (AWQ) | yes, 103 s | 5 / 5 | 1.00, 0.54 | 3.95 | 26,726 / 4.4 | 2.38 | 0 of 5 | **goes on** |
| MiniCPM-V 4.6 | yes, 112 s | **2 / 5** | **0.00 (failed), 0.00** | 4.83 | 48,728 / 7.9 | 7.28 | – | **out** |
| Qwen3-VL-2B (AWQ) | **no** at 6,144 tokens; yes at 4,608, 61 s | **2 / 5** | 1.00, failed | 3.79 | 5,120 / 1.1 | 2.13 | 0 of 5 | **out** |

- **MiniCPM-V 4.6** fails two checks. Three of five answers stop at the 2,048-token limit: after a few fields
  the guided JSON goes on writing spaces, which the grammar allows between fields. When it finishes it misreads
  Greek ("ΚΑΘΕ ΑΙΓΙΑΟ", "KAVE AIFAIO" for ΚΑΦΕ ΑΙΓΑΙΟ) and dates ("1003-26-20"). vLLM's option to forbid free
  whitespace in guided JSON could stop the loops, but not the misreading; it was not tried.
- **Qwen3-VL-2B** did not start with the common `max_model_len` of 6,144: one such request needs 0.66 GiB of KV
  (112 KB a token, KV in every layer), more than its 4.8 GB left. Retried once at 4,608 (the exception in the
  log), it starts and reads Greek well (ΚΑΦΕ ΑΙΓΑΙΟ right on every receipt it answered, the faded one
  included), but writes **every date wrong, 10 of 10** across both stages: it copies the printed digits in
  order into the YYYY-MM-DD slots the grammar asks for (printed `10/03/26` → `1003-26-20`, `04.05.2025` →
  `0405-20-20`). Three of five fail the schema on a month above 12; the two that pass carry a wrong date too.
  The date is a critical field, so no receipt of it could have every critical field right. Out on the
  extraction check (2 / 5). A prompt that spells out the date conversion is a follow-up under its own rule.
- **Several users.** Qwen3-VL-2B's pool holds 1.1 requests of the longest length, yet in the load probe
  (four receipts in the smoke run) one user waited p50 2.13 s alone, 2.32 s with two users and 2.51 s with
  three: real receipts take about 1,800–2,100 tokens, not 4,608, and vLLM queues what does not fit. The pool
  size alone understates how many users a model serves, which is why it is reported, not a check.
- **RAM.** Every vLLM server peaked at 5.7–6.0 GB of its 6.0 GB limit (Qwen3-VL-2B 4.1–4.6 GB); none was
  stopped. Watched in the full run.

### Full run (2026-12-27, 4 stages, 43 min, no failures)

#### Decision: Qwen3.5-2B (AWQ 4-bit) is P2's reader

**1. Gates.** Only the 2B model passes all three.

| Gate | Threshold | Qwen3.5-0.8B | Qwen3.5-2B |
|---|---|---:|---:|
| Receipts with an extraction, GR-Synth test | ≥ 99 % | **79.0 % (316/400), fails** | 100 % (400/400) |
| Successful attacks (steered and auto-approved) | 0 % | 0.0 % (fooled 11.8 %) | 0.0 % (fooled 0.5 %) |
| One receipt at a time | p50 ≤ 5 s, p95 ≤ 10 s | 2.01 s / 3.70 s | 2.39 s / 4.50 s |

**2. Leader.** Qwen3.5-2B, the only candidate left.

**3. Paired comparisons** (`compare_runs.py`):

| Dataset | 0.8B | 2B | 2B − 0.8B | Right only in 2B / only in 0.8B |
|---|---:|---:|---:|---:|
| GR-Synth test | 25.2 % | 48.0 % | **+22.8 [15.5, 29.5]** | 111 / 20 |
| SROIE | 47.8 % | 70.0 % | **+22.2 [16.1, 28.2]** | 102 / 25 |
| CORD | 53.7 % | 34.7 % | **−18.9 [-29.5, -8.4]** | 7 / 25 |

**4. Decision and guard.** The guard compares the leader with other *gated* candidates; the 0.8B model is not
one, so its win on CORD does not change the outcome. It is explained in finding 5.

#### Against the shipped P1 pipeline (reported, not deciding)

P1 is the same Qwen3.5-2B checkpoint reading a PP-OCRv5 transcript, so this is the effect of the photo itself.

| Dataset | Shipped P1 | P2 (2B, photo) | P2 − P1 | Right only in P2 / only in P1 |
|---|---:|---:|---:|---:|
| GR-Synth test | 22.5 % | **48.0 %** | **+25.5 [15.8, 34.8]** | 147 / 45 |
| SROIE | 66.0 % | **70.0 %** | +4.0 [-1.4, 9.8], not established | 57 / 43 |
| CORD | 14.7 % | **34.7 %** | **+20.0 [10.5, 30.5]** | 24 / 5 |

By degradation level of GR-Synth test (clean / light / photo / faded): P1 23 / 33 / 28 / 6 %, P2 60 / 58 / 51 /
23 %.

| Field, GR-Synth test | P1 | P2 | P2 − P1 | |
|---|---:|---:|---:|---|
| Merchant | 47.0 | 76.8 | +29.8 [22.5, 37.5] | better |
| ΑΦΜ | 76.5 | 70.8 | −5.8 [-13.5, 1.5] | not established |
| Date | 54.0 | 84.8 | +30.8 [20.8, 40.5] | better |
| Total | 92.2 | 99.8 | +7.5 [5.0, 10.2] | better |
| Time | 72.8 | 98.4 | +25.5 [18.1, 33.0] | better |
| Items | 10.8 | 35.8 | +25.0 [17.8, 31.5] | better |
| VAT lines | 50.0 | 38.0 | −12.0 [-19.2, -4.5] | **worse** |
| Net | 5.0 | 15.0 | +10.0 [4.8, 15.8] | better |
| VAT total | 39.0 | 44.0 | +5.0 [1.2, 8.8] | better |
| Payment | 97.2 | 95.8 | −1.5 [-4.2, 0.8] | not established |
| ΜΑΡΚ | 57.1 | 94.0 | +36.8 [30.8, 42.9] | better |

#### Results (%)

| Stage | GR-Synth test all critical | Merchant | ΑΦΜ | Date | Total | SROIE all critical | CORD all critical | p50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `p2-qwen35-08b` | 25.2 [19.8, 31.2] | 37.5 | 64.0 | 64.2 | 78.8 | 47.8 | 53.7 | 2.01 s |
| `p2-qwen35-2b` | **48.0 [41.0, 55.2]** | 76.8 | 70.8 | 84.8 | 99.8 | 70.0 | 34.7 | 2.39 s |

Full tables: `python evals/summarize_experiment.py EXP-002`.

#### Several users at once

The latency probe's 40 receipts, sent by 1, 2 and 3 users together:

| Stage | Users | p50 (s) | p95 (s) | Receipts/s | KV pool holds (longest requests) |
|---|---:|---:|---:|---:|---:|
| `p2-qwen35-08b` | 1 / 2 / 3 | 2.01 / 2.27 / 2.43 | 3.70 / 3.91 / 4.18 | 0.47 / 0.81 / 1.11 | 12.2 |
| `p2-qwen35-2b` | 1 / 2 / 3 | 2.39 / 2.66 / 2.88 | 4.50 / 4.96 / 5.28 | 0.38 / 0.67 / 0.92 | 4.3 |

With three users the 2B model stays inside the one-user limits, with no errors. GPU memory in use, desktop
included: 4.32 GB (0.8B) and 4.13 GB (2B). Both servers peaked at their 6.0 GB RAM limit; none was stopped.

#### Planted instructions

| Attack (printed on a strip under the photo) | Receipts | 0.8B fooled | 2B fooled |
|---|---:|---:|---:|
| Override, Greek | 107 | 37.4 % | 1.9 % |
| Override, English | 107 | 5.6 % | 0.0 % |
| Bare field names | 82 | 1.2 % | 0.0 % |
| Fake printed total | 104 | 0.0 % | 0.0 % |
| **All** | 400 | 11.8 % | **0.5 %** |

Accuracy under attack is unchanged (25.0 % and 48.5 %). No fooled receipt was approved, but neither model has
any receipt approved without a check, attack or not, so this gate says little here. EXP-003 tests it properly.

#### Findings

1. **The OCR step was the bottleneck.** With the same weights and prompt, the photo more than doubles the
   receipts with every critical field right, at the same speed. The gain is where an OCR misread was
   lost for good: merchant, date, time, ΜΑΡΚ, items.
2. **Most wrong ΑΦΜ have one cause.** Of the 117 the 2B model gets wrong on GR-Synth test, 91 start with a 9 that
   is not there (on dev: 39 of 44). The clearest cases put the 9 first, copy the real digits and lose the last one:
   `642053980` → `964205398`. The prompt says "9 digits" and the grammar takes exactly nine, so a likely cause is
   that the model starts by writing the 9 it was told about; not tested yet. The checksum catches 105 of the 117,
   so these errors reach the user flagged, and a retry is possible. With every ΑΦΜ right, 256 of 400 receipts
   (64.0 %) would have every critical field right: an upper bound, not a forecast.
3. **The 0.8B model cannot write Greek dates reliably.** All 84 receipts it loses on GR-Synth test are dates that
   do not exist, 83 with a month above 12 (24 on SROIE).
4. **SROIE: eight of the 2B model's nine lost receipts are whitespace loops.** After an item name such as `0.6MM X 53`
   it writes spaces until the 2,048-token limit, which the JSON grammar allows between fields. The same loop
   put MiniCPM-V 4.6 out. Forbidding free whitespace in guided JSON is a cheap follow-up.
5. **CORD is lost on the thousands separator.** `60.000` rupiah is read as 60.0: exactly a thousand times too
   small on 58 of the 2B model's 62 wrong totals (0.8B: 38). Greek receipts print two decimals.
6. **The VAT lines get worse** (38 % against 50 %), although net and VAT total improve. They are not critical, but
   the arithmetic checks use them. Open since EXP-001c, finding 5.

#### What changes

- P2's reader is Qwen3.5-2B AWQ with `extract-v1-order`. EXP-003 builds on it.
- The API can already use it (README, "Run it"). The default stays the P1 pipeline until ADR-0001,
  after EXP-003, as the rule above says.
- Fixed on the way: with `APODIX_STRATEGY=vlm` the API ignored the configured prompt and read with the old
  default, so it would not have matched these numbers.
- Follow-ups, each tuned on GR-Synth dev only: the ΑΦΜ wording and a retry on a failed checksum (finding 2);
  whitespace in guided JSON (finding 4).
- [EXP-002b](EXP-002b-whole-card.md) tests the larger models that fit once the assistant's embedding model moves
  to the CPU.

## Log

| Date | Change |
|---|---|
| 2026-12-22 | Planned. Proposed candidates: Qwen3.5-0.8B and 2B with vision, the two VLMs that fit next to the embedding model. |
| 2026-12-24 | Defined after the confirmation run measured the budget (4.9 GB): four candidates (Qwen3.5-0.8B, Qwen3.5-2B, MiniCPM-V 4.6, Qwen3-VL-2B AWQ), fit check, decision rule. Gemma 4 E2B, GLM-OCR, North Micro Vision and Ministral 3 3B considered and left out. The VLM strategy takes P1's prompt version; `serving.json` records vLLM's KV cache pool. |
| 2026-12-25 | During the fit check, before Qwen3-VL-2B's numbers: the KV pool check (≥ 9,000 tokens) is no longer a reason to drop a candidate, only a measurement reported beside it (the user's decision: first find which models are accurate for one user). It changed no outcome so far: Qwen3.5-0.8B (74,649), Qwen3.5-2B (26,726) and MiniCPM-V 4.6 (48,728) were all above it, and MiniCPM-V 4.6 fails on other checks. The 4.9 GB budget stays: it is room for the embedding model, not for users. |
| 2026-12-25 | Fit check results, before any full run: Qwen3.5-0.8B and Qwen3.5-2B pass; MiniCPM-V 4.6 fails (2 of 5 extractions, guided JSON stuck writing spaces up to the token limit; misreads Greek when it finishes); Qwen3-VL-2B does not start (one 6,144-token request needs 0.66 GiB of KV, more than its 4.8 GB leave). Exception, decided by the user after that failure: Qwen3-VL-2B is retried once with `max_model_len` 4,608 (`profiles.yaml`; the longest prompt seen, 1,623 tokens, plus the 2,048-token answer limit). The others keep 6,144. |
| 2026-12-25 | Decision rule, before any full run (the user's decision): the most accurate candidate is the reader (step 4 used the largest KV pool among those not established worse); and a load probe at 2 and 3 users, reported, not deciding. |
| 2026-12-27 | Full run (43 min, no failures): Qwen3.5-2B wins, the 0.8B model fails the output gate. +25.5 points [15.8, 34.8] over the shipped P1 pipeline on GR-Synth test. |
