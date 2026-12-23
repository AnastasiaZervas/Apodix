# EXP-001b: fixing the winner's errors, one change at a time

| | |
|---|---|
| **Status** | Defined 2026-12-23; decision rule fixed before any result |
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

### Full run

Pending.

## Log

| Date | Change |
|---|---|
| 2026-12-23 | Experiment defined after the EXP-001 analysis; decision rule written before any run. |
| 2026-12-23 | Smoke test: 8 stages pass; the grammar writes the fields in the version's order. |
