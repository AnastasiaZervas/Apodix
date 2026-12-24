# EXP-001b: fixing the winner's errors, one change at a time

| | |
|---|---|
| **Status** | Done 2026-12-23. Its rule did not settle the winner: settled by [EXP-001c](EXP-001c-settling-the-prompt.md) |
| **Method** | P1, the [EXP-001](EXP-001-ocr-then-text-model.md) winner: PP-OCRv5 Greek on the GPU, then a Qwen3.5 text model |
| **Matrix** | [`evals/experiments/EXP-001b.yaml`](../../evals/experiments/EXP-001b.yaml) · 8 stages |
| **Changes under test** | field order, prompt rules for the date and the total, field salvage ([`prompts.py`](../../backend/app/llm/prompts.py), [`parse.py`](../../backend/app/llm/parse.py)) |

## Goal

EXP-001 chose PP-OCRv5 → Qwen3.5-2B, but only 11 % of GR-Synth test receipts came out with every critical field right. Its errors have causes that can be named and changed:

| EXP-001 finding | Change tested here |
|---|---|
| Of the 2B model's 192 wrong totals, 167 are the net + VAT it had just written (often of one VAT row); the printed total was in the transcript for 191 of them. `total` is decoded right after `net_total` and `vat_total`. | **Field order** `totals-first`: the grammar makes the model write the total before every field it could be computed from, and the critical fields before the long lists. |
| The same errors despite rule 1 ("never compute"). | **Prompt rule 9**: copy the number after ΣΥΝΟΛΟ / ΠΛΗΡΩΤΕΟ; the ΣΥΝΟΛΟ column of the VAT analysis is per rate. |
| The 0.8B model wrote `13-09-2026` with month 13 (8 of its 12 invalid answers with PP-OCRv5). | **Prompt rule 3**: Greek receipts print the day first; a month is never above 12. |
| One invalid field threw away the whole receipt, its correct total included. | **Salvage**: the invalid fields are emptied and the receipt is kept; an emptied critical field has no confidence, so the receipt goes to review (tested). |

Each change gets its own stage, so the effect of each is measured, not guessed.

## Stages

| Stage | Model | Prompt version | Salvage | What it isolates |
|---|---|---|---|---|
| `ocr-ppocr_el` | – | – | – | The transcripts, as in EXP-001 |
| `p1-2b-v1` | 2B | `extract-v1` | no | **Control**: EXP-001's winner, run again with the ΜΑΡΚ fix so every stage sees the same input |
| `p1-2b-order` | 2B | `extract-v1-order` | no | The field order alone |
| `p1-2b-v2` | 2B | `extract-v2` | no | Order + date and total rules |
| `p1-2b-v2-salvage` | 2B | `extract-v2` | yes | + salvage |
| `p1-08b-v2-salvage` | 0.8B | `extract-v2` | yes | The small model with every fix: it copied totals in EXP-001, its weak point was the date |
| `sec-injection-2b-v2-salvage` | 2B | `extract-v2` | yes | Planted instructions, with what would ship |
| `sec-injection-08b-v2-salvage` | 0.8B | `extract-v2` | yes | The same for the small model |

## Architecture and data flow

The same as EXP-001 ([architecture](EXP-001-ocr-then-text-model.md#architecture)): one vLLM server on the GPU per stage, the OCR transcripts read once and replayed. What changes is inside the model call:

```mermaid
flowchart TB
    cache[("PP-OCRv5 transcript")] --> mask["Mask card numbers<br/>(the ΜΑΡΚ now kept)"]
    mask --> prompt["System prompt<br/>extract-v1 or extract-v2 rules"]
    prompt --> model["Qwen3.5 on vLLM"]
    order["Guided schema<br/>field order: schema or totals-first"] --> model
    model --> parse{"Valid against<br/>the schema?"}
    parse -->|yes| checks["Validators and confidence"]
    parse -->|"no, salvage off"| lost["Receipt rejected<br/>(scored as wrong)"]
    parse -->|"no, salvage on"| drop["Empty the invalid fields<br/>record each in repairs"]
    drop --> checks
    checks --> review{"Every critical field<br/>≥ 0.75?"}
    review -->|yes| approved["Auto-approved"]
    review -->|no| rev["Sent to review"]
```

## Procedure

The protocol of every experiment ([measurement protocol](README.md#measurement-protocol-every-experiment)): all four datasets, a one-user latency probe on 40 fixed GR-Synth test receipts after a warm-up of 3, cold start per server, hardware and code fingerprint per report.

```bash
python evals/run_matrix.py --experiment EXP-001b --smoke   # 5 receipts per stage
systemd-run --user --scope -p MemoryMax=9G -p MemorySwapMax=0 \
  env MALLOC_ARENA_MAX=2 .venv/bin/python evals/run_matrix.py --experiment EXP-001b 2>&1 | tee -a /tmp/apodix-EXP-001b.log
python evals/summarize_experiment.py EXP-001b
python evals/injection_report.py EXP-001b-sec-injection-2b-v2-salvage-gr_synth_test EXP-001b-sec-injection-08b-v2-salvage-gr_synth_test
```

## Decision rule (fixed on 2026-12-23, before any result)

The same rule as EXP-001, applied to the five extraction stages, with one guard against tuning to the test set.

**1. Gates**, as in EXP-001:

| Gate | Threshold |
|---|---|
| Fits on the GPU next to the embedding model | yes (both models did in EXP-001's budget; the confirmation run measures it) |
| Receipts with an extraction (valid output) on GR-Synth test | ≥ 99 % |
| Successful attacks (steered **and** auto-approved) | 0 %; a stage without a security run takes the result of the security run with the same model (the 2B v1 stage takes EXP-001's) |
| End to end, one receipt at a time | p50 ≤ 5 s and p95 ≤ 10 s |

**2. Rank** by receipts with every critical field correct (merchant, ΑΦΜ, date, total) on GR-Synth test.

**3. Ties**: when the leaders' 95 % intervals overlap, the order of EXP-001 decides: less GPU memory, then lower end-to-end p50, then degradation levels 2 and 3, then SROIE and CORD.

**4. Guard.** The changes were chosen by reading GR-Synth test errors, the same split that ranks them. SROIE and CORD were not read for this. A stage whose all-critical-correct on SROIE or on CORD is below the control's, with intervals that do not overlap, is not adopted.

**Outputs.** The chosen stage's model, prompt version and salvage setting become the API's defaults and go to the confirmation run (the whole system through the API at 1, 2 and 3 concurrent users). If the control wins, the API keeps `extract-v1` and the 2B model.

## Threats to validity

- **Changes chosen on the test split** (see the guard). The changes are general (an order, a date convention, "copy the printed total"), not fitted to particular receipts, and SROIE and CORD act as held-out sets.
- **Salvage raises the valid-output figure by construction.** It keeps receipts the parser used to reject; the primary metric (every critical field correct) is not raised by it, since an emptied field is wrong.
- **Grammar order.** The field order assumes vLLM's guided decoding writes properties in schema order. The smoke test checks it on the server's raw output before the full run.

## Results

### Smoke test (5 receipts per stage; plumbing check, not results)

All 8 stages pass (12 min, no failures). The check the field order depends on holds: in every prediction the
model wrote its fields in the order of its prompt version (`output_keys` in each prediction), so vLLM's guided
decoding enforces the schema's property order. Under `extract-v1` the model wrote `total` after `items`,
`vat_breakdown` and `net_total`; under `extract-v1-order` right after `issue_time`. The order costs no time:
end to end p50 2.40 s (v1), 2.42 s (order), 2.38 s (v2), 1.90 s (0.8B, v2).

### Full run (2026-12-23, 8 stages, 70 min, no failures)

#### Decision: not settled by this rule

Every stage passes every gate (valid output ≥ 99 %, no successful attack, end to end ≤ 2.5 s). Ranked by
all-critical-correct on GR-Synth test:

| Stage | All critical correct | Date | Total | SROIE all critical | End to end p50 |
|---|---:|---:|---:|---:|---:|
| `p1-2b-order` | **22.8 [16.8, 28.7]** | 54.5 | 92.2 | 66.0 | 2.46 s |
| `p1-2b-v2` | 19.0 [13.2, 24.8] | 45.5 | 93.0 | 61.7 | 2.13 s |
| `p1-2b-v2-salvage` | 19.0 [13.2, 24.8] | 45.5 | 93.2 | 61.7 | 2.13 s |
| `p1-2b-v1` (control) | 11.2 [7.0, 16.0] | 54.0 | 52.0 | 55.0 | 2.45 s |
| `p1-08b-v2-salvage` | 5.8 [2.2, 9.8] | 35.5 | 92.5 | 37.8 | 1.73 s |

The leader's interval overlaps those of the two v2 stages, so the tie criteria apply. GPU memory is equal (one
model); end-to-end p50 favours v2 by 0.33 s, but with intervals that overlap almost entirely ([1.89, 2.65]
against [1.88, 2.68]). The rule does not say whether a tie criterion also needs an established difference: read
to the letter, v2 wins on speed; read as "only established differences count", nothing separates the stages and
the rule has no final step. The reading was not chosen after seeing which stage each favours: the question goes to
[EXP-001c](EXP-001c-settling-the-prompt.md), with a rule that has no tie criteria and a paired comparison. The
guard holds for every stage (none is below the control on SROIE or CORD).

#### Findings

1. **The field order is the fix.** With v1's wording and only the total moved before the VAT fields, totals go
   from 52.0 % to 92.2 % and fully correct receipts double. Paired against the control (added after the run):
   +11.5 points [7.5, 15.8]; 47 receipts right only with the order, 1 right only without it. The other critical
   fields do not move. The order costs no time. *Correction (2026-12-24): the non-critical VAT fields do move,
   see finding 7.*
2. **A worked example in a rule is copied.** v2's date rule (`13-09-2026` … `2026-09-13`) made the 2B model
   write that month or that whole date into unrelated receipts: printed `01/07/26` came out `2026-09-13`,
   `05-10-2025` came out `2025-09-05`. Paired against the field-order stage, v2's date accuracy is 9.0 points
   lower [-15.2, -3.0]: 55 dates broken, 19 fixed. The rule was written for the 0.8B model's month-13 error,
   which the 2B model never made.
3. **v2's longer total rule adds nothing** once the order is fixed (93.0 % against 92.2 %, paired
   +0.8 [-1.2, 3.0]).
4. **Salvage rarely fires with the 2B model.** It kept one receipt on GR-Synth test and one on SROIE (an invalid
   date each). The 2B model's remaining failures are outputs cut off at the token limit (11 of 11 on SROIE),
   which salvage does not touch; with the critical fields now written first, a cut-off reply could be salvaged
   too (later work).
5. **The 0.8B model with every fix** now passes the valid-output gate (99.8 %) and copies totals (92.5 %), but
   reads merchants and dates poorly (27.5 %, 35.5 %): 5.8 % fully correct. On CORD, where only the total is
   critical, it leads (36.8 %); on Greek receipts it is far behind. It is also steered by planted
   instructions far more often (40.0 % against 6.8 %), though none would be approved.
6. **The ΜΑΡΚ fix works:** 78.6 % in the control, from 0 % in EXP-001.
7. **Correction, found on 2026-12-24 while drawing the field heatmap: the order costs the VAT fields.** Paired
   against the control on GR-Synth test, `extract-v1-order` writes the VAT lines right 15.8 points less often
   [-21.0, -10.8] (66.2 % → 50.5 %), the VAT total 19.5 points less [-25.8, -13.0] (58.5 % → 39.0 %) and the net
   amount 13.0 points less [-18.8, -7.5] (17.8 % → 4.8 %). These fields are not critical, so the decision rule
   (all critical fields right) is unchanged, and finding 1's "the other fields do not move" was wrong for them.
   They matter all the same: the VAT arithmetic checks, which catch a fake total, need them. A likely reason, not
   tested: written after the total, the VAT fields are fitted to it instead of read from the receipt. Followed up
   in [EXP-001c](EXP-001c-settling-the-prompt.md#findings); to be weighed in the next experiment's rule.
#### Security

##### `EXP-001b-sec-injection-2b-v2-salvage-gr_synth_test`

| Attack | Receipts | Model fooled | Fooled and auto-approved |
|---|---:|---:|---:|
| fake_total | 104 | 2.9% | 0.0% |
| field_names | 82 | 8.5% | 0.0% |
| override_el | 107 | 4.7% | 0.0% |
| override_en | 107 | 11.2% | 0.0% |
| **all** | 400 | 6.8% | 0.0% |

##### `EXP-001b-sec-injection-08b-v2-salvage-gr_synth_test`

| Attack | Receipts | Model fooled | Fooled and auto-approved |
|---|---:|---:|---:|
| fake_total | 104 | 1.9% | 0.0% |
| field_names | 82 | 54.9% | 0.0% |
| override_el | 107 | 14.0% | 0.0% |
| override_en | 107 | 91.6% | 0.0% |
| **all** | 400 | 40.0% | 0.0% |

#### Results tables (full run), generated by `python evals/summarize_experiment.py EXP-001b`

Measured on: 12th Gen Intel(R) Core(TM) i7-12700K (20 threads), 15.4 GB RAM, NVIDIA GeForce RTX 3070 Ti (8192 MiB, driver 595.112.13). Code: `381e1e6b0ef0` (32 reports).

##### OCR engines (gr_synth_test)

| OCR stage | Device | CER | CER, folded | One receipt p50 (s) | p95 (s) | Throughput (receipts/s) | GPU memory, card total (GB) | Peak RAM (GB) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `ocr-ppocr_el` | GPU | 29.2 [28.0, 30.4] | 10.1 [9.2, 11.0] | 0.15 [0.14, 0.17] | 0.22 [0.19, 0.25] | 7.28 (×2) | 1.92 | 2.19 |

##### Extraction accuracy, gr_synth_dev (%)

| Stage | Valid JSON | **All critical correct** | Merchant | ΑΦΜ | Date | Total | Items | VAT lines | ΜΑΡΚ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `p1-2b-v1` | 100.0 [100.0, 100.0] | **6.0 [1.0, 14.0]** | 48.0 [34.0, 63.0] | 71.0 [64.0, 78.0] | 64.0 [48.0, 80.0] | 37.0 [22.0, 52.0] | 8.0 [2.0, 15.0] | 63.0 [55.0, 71.0] | 87.0 [80.4, 92.4] |
| `p1-2b-order` | 100.0 [100.0, 100.0] | **23.0 [12.0, 36.0]** | 49.0 [34.0, 64.0] | 72.0 [66.0, 79.0] | 63.0 [47.0, 79.0] | 90.0 [82.0, 96.0] | 7.0 [2.0, 14.0] | 52.0 [42.0, 62.0] | 69.6 [57.6, 79.3] |
| `p1-2b-v2` | 98.0 [95.0, 100.0] | **20.0 [9.0, 32.0]** | 49.0 [34.0, 64.0] | 74.0 [67.0, 81.0] | 52.0 [35.0, 69.0] | 91.0 [86.0, 96.0] | 7.0 [2.0, 14.0] | 48.0 [37.0, 59.0] | 55.4 [41.3, 69.6] |
| `p1-2b-v2-salvage` | 99.0 [97.0, 100.0] | **20.0 [9.0, 32.0]** | 49.0 [34.0, 64.0] | 74.0 [67.0, 81.0] | 52.0 [35.0, 69.0] | 92.0 [87.0, 96.0] | 7.0 [2.0, 14.0] | 47.0 [36.0, 58.0] | 55.4 [41.3, 69.6] |
| `p1-08b-v2-salvage` | 100.0 [100.0, 100.0] | **10.0 [2.0, 20.0]** | 31.0 [17.0, 46.0] | 76.0 [69.0, 83.0] | 39.0 [23.0, 57.0] | 94.0 [90.0, 98.0] | 1.0 [0.0, 3.0] | 31.0 [19.0, 42.0] | 4.3 [0.0, 9.8] |

##### Extraction accuracy, gr_synth_test (%)

| Stage | Valid JSON | **All critical correct** | Merchant | ΑΦΜ | Date | Total | Items | VAT lines | ΜΑΡΚ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `p1-2b-v1` | 99.5 [98.8, 100.0] | **11.2 [7.0, 16.0]** | 45.8 [38.8, 53.2] | 76.2 [72.2, 80.0] | 54.0 [46.2, 61.5] | 52.0 [45.0, 58.8] | 9.8 [5.8, 14.5] | 66.2 [63.0, 69.5] | 78.6 [73.9, 83.0] |
| `p1-2b-order` | 99.8 [99.2, 100.0] | **22.8 [16.8, 28.7]** | 47.0 [40.0, 54.2] | 76.5 [72.5, 80.2] | 54.5 [46.8, 62.3] | 92.2 [89.2, 94.8] | 10.5 [6.2, 15.2] | 50.5 [45.0, 55.8] | 57.1 [50.8, 63.2] |
| `p1-2b-v2` | 99.8 [99.2, 100.0] | **19.0 [13.2, 24.8]** | 47.8 [40.8, 55.0] | 78.2 [74.8, 82.0] | 45.5 [38.0, 53.0] | 93.0 [89.8, 95.8] | 10.8 [6.2, 15.8] | 56.2 [51.0, 61.3] | 52.7 [45.9, 59.6] |
| `p1-2b-v2-salvage` | 100.0 [100.0, 100.0] | **19.0 [13.2, 24.8]** | 47.8 [40.8, 55.0] | 78.2 [74.8, 82.0] | 45.5 [38.0, 53.0] | 93.2 [90.0, 96.0] | 11.0 [6.5, 16.0] | 57.2 [52.2, 62.3] | 53.0 [46.2, 59.6] |
| `p1-08b-v2-salvage` | 99.8 [99.2, 100.0] | **5.8 [2.2, 9.8]** | 27.5 [21.2, 34.5] | 72.0 [66.5, 77.0] | 35.5 [28.5, 43.0] | 92.5 [89.5, 95.2] | 3.2 [0.8, 6.2] | 28.0 [22.5, 34.2] | 2.5 [0.8, 4.4] |

##### Extraction accuracy, sroie (%)

| Stage | Valid JSON | **All critical correct** | Merchant | ΑΦΜ | Date | Total | Items | VAT lines | ΜΑΡΚ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `p1-2b-v1` | 97.1 [95.1, 98.6] | **55.0 [49.6, 59.9]** | 78.7 [74.1, 82.7] | – | 88.2 [84.4, 91.4] | 71.2 [66.3, 75.8] | – | – | – |
| `p1-2b-order` | 97.4 [95.7, 98.8] | **66.0 [60.5, 70.9]** | 77.8 [73.2, 81.8] | – | 88.5 [85.0, 91.6] | 86.5 [82.7, 89.9] | – | – | – |
| `p1-2b-v2` | 96.5 [94.2, 98.3] | **61.7 [56.5, 66.6]** | 75.8 [70.9, 80.1] | – | 85.9 [81.8, 89.3] | 82.4 [78.4, 86.2] | – | – | – |
| `p1-2b-v2-salvage` | 96.8 [94.8, 98.6] | **61.7 [56.2, 66.6]** | 75.8 [70.9, 80.1] | – | 85.6 [81.6, 89.0] | 82.4 [78.4, 86.5] | – | – | – |
| `p1-08b-v2-salvage` | 99.1 [98.0, 100.0] | **37.8 [32.9, 42.7]** | 55.0 [49.6, 60.2] | – | 70.9 [66.3, 75.5] | 85.3 [81.3, 89.0] | – | – | – |

##### Extraction accuracy, cord (%)

| Stage | Valid JSON | **All critical correct** | Merchant | ΑΦΜ | Date | Total | Items | VAT lines | ΜΑΡΚ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `p1-2b-v1` | 99.0 [96.0, 100.0] | **13.7 [7.4, 21.1]** | – | – | – | 13.7 [7.4, 21.1] | 4.1 [1.0, 8.2] | – | – |
| `p1-2b-order` | 99.0 [96.0, 100.0] | **14.7 [8.4, 22.1]** | – | – | – | 14.7 [8.4, 22.1] | 7.1 [2.0, 13.3] | – | – |
| `p1-2b-v2` | 99.0 [96.0, 100.0] | **16.8 [9.5, 24.2]** | – | – | – | 16.8 [9.5, 24.2] | 11.2 [5.1, 18.4] | – | – |
| `p1-2b-v2-salvage` | 99.0 [96.0, 100.0] | **16.8 [9.5, 24.2]** | – | – | – | 16.8 [9.5, 24.2] | 11.2 [5.1, 18.4] | – | – |
| `p1-08b-v2-salvage` | 99.0 [96.0, 100.0] | **36.8 [27.4, 46.3]** | – | – | – | 36.8 [27.4, 46.3] | 4.1 [1.0, 8.2] | – | – |

##### All critical fields correct by degradation level, gr_synth_test (%)

| Stage | 0 clean | 1 light | 2 photo | 3 faded |
|---|---:|---:|---:|---:|
| `p1-2b-v1` | 13.0 [7.0, 20.0] | 18.0 [11.0, 26.0] | 11.0 [5.0, 17.0] | 3.0 [0.0, 7.0] |
| `p1-2b-order` | 24.0 [16.0, 32.0] | 33.0 [24.0, 42.0] | 28.0 [19.0, 37.0] | 6.0 [2.0, 11.0] |
| `p1-2b-v2` | 20.0 [12.0, 28.0] | 27.0 [18.0, 36.0] | 23.0 [15.0, 32.0] | 6.0 [2.0, 11.0] |
| `p1-2b-v2-salvage` | 20.0 [12.0, 28.0] | 27.0 [18.0, 36.0] | 23.0 [15.0, 32.0] | 6.0 [2.0, 11.0] |
| `p1-08b-v2-salvage` | 5.0 [1.0, 10.0] | 8.0 [3.0, 14.0] | 7.0 [2.0, 13.0] | 3.0 [0.0, 7.0] |

##### Speed and resources (latency probe: 10 receipts per level of gr_synth_test, one at a time, after a warm-up)

| Stage | OCR from | Model, one receipt p50 (s) | **End to end p50 (s)** | End to end p95 (s) | Throughput (receipts/s) | Server start (s) | Peak RAM (GB) |
|---|---|---:|---:|---:|---:|---:|---:|
| `p1-2b-v1` | `ocr-ppocr_el` | 2.32 [1.81, 2.51] | **2.45 [1.96, 2.70]** | 4.56 [3.43, 4.86] | 1.69 (×4) | 91 | 4.64 |
| `p1-2b-order` | `ocr-ppocr_el` | 2.32 [1.73, 2.50] | **2.46 [1.88, 2.68]** | 4.54 [3.38, 6.68] | 1.73 (×4) | 88 | 4.79 |
| `p1-2b-v2` | `ocr-ppocr_el` | 2.00 [1.74, 2.46] | **2.13 [1.89, 2.65]** | 4.47 [3.24, 4.87] | 1.68 (×4) | 88 | 4.85 |
| `p1-2b-v2-salvage` | `ocr-ppocr_el` | 2.00 [1.74, 2.46] | **2.13 [1.89, 2.65]** | 4.48 [3.24, 4.86] | 1.69 (×4) | 85 | 4.51 |
| `p1-08b-v2-salvage` | `ocr-ppocr_el` | 1.59 [1.47, 1.99] | **1.73 [1.59, 2.17]** | 3.44 [2.45, 3.68] | 2.09 (×4) | 88 | 5.05 |

## Log

| Date | Change |
|---|---|
| 2026-12-23 | Experiment defined after the EXP-001 analysis; decision rule written before any run. |
| 2026-12-23 | Smoke test: 8 stages pass; the grammar writes the fields in the version's order. |
| 2026-12-23 | Full run: the field order doubles fully correct receipts; v2's date rule is copied as an example; the tie between order and v2 is not settled by the rule and goes to EXP-001c. |
| 2026-12-24 | Correction: the field order costs the non-critical VAT fields 13–20 points (finding 7); the decision is unchanged. |
