# EXP-001c: settling the prompt of the first release

| | |
|---|---|
| **Status** | Done 2026-12-24 · **ships the control: `extract-v1-order`, salvage off** |
| **Method** | P1: PP-OCRv5 Greek on the GPU, then Qwen3.5-2B |
| **Matrix** | [`evals/experiments/EXP-001c.yaml`](../../evals/experiments/EXP-001c.yaml) · 5 stages |
| **Comparison** | [`evals/compare_runs.py`](../../evals/compare_runs.py): paired, receipt by receipt |

## Why this experiment exists

[EXP-001b](EXP-001b-prompt-for-the-winner.md) found that writing the total before the VAT fields doubles the share of fully correct receipts (11.2 % → 22.8 % on GR-Synth test). Its rule did not settle the winner: the field-order stage led on accuracy, the two v2 stages (19.0 %) were 0.33 s faster, and neither difference was established. The rule did not say whether a tie criterion also needs an established difference. Choosing a reading after seeing which one each favours would make the rule pointless, so the question is settled by a run instead.

EXP-001b also showed why v2 lost: its date rule carried a worked example (`13-09-2026` → `2026-09-13`), and the 2B model wrote that example's month or date into unrelated receipts. A paired comparison of the two stages (added after the run, so not part of its decision) puts v2's date accuracy 9.0 points below the field-order stage, [-15.2, -3.0].

## Stages

| Stage | Prompt version | Salvage | Role |
|---|---|---|---|
| `ocr-ppocr_el` | – | – | Transcripts, as in EXP-001 and EXP-001b |
| `p1-2b-order` | `extract-v1-order` | no | **Control**: EXP-001b's most accurate stage, unchanged |
| `p1-2b-v3-salvage` | `extract-v3` | yes | **Candidate**: the control's order and wording, rule 3 without an example date, and salvage |
| `sec-injection-2b-order` | `extract-v1-order` | no | The control's own security run (in EXP-001b it borrowed another stage's) |
| `sec-injection-2b-v3-salvage` | `extract-v3` | yes | The candidate's security run |

`extract-v3` differs from `extract-v1-order` in rule 3 only (tested):

| | Rule 3 |
|---|---|
| v1, v1-order | `issue_date is YYYY-MM-DD (receipts print DD/MM/YYYY or DD-MM-YY). issue_time is HH:MM, 24-hour clock.` |
| v3 | `issue_date is YYYY-MM-DD. Greek receipts print the day first, then the month, then the year (DD/MM/YYYY or DD-MM-YY): write them back as year, month, day. The month is never above twelve. issue_time is HH:MM, 24-hour clock.` |

Rule 9 stays as in v1: v2's longer total rule added nothing once the order was fixed (92.2 % against 93.0 %, not established). Architecture and data flow are those of [EXP-001b](EXP-001b-prompt-for-the-winner.md#architecture-and-data-flow).

## Decision rule (fixed on 2026-12-24, before any result)

**1. Gates**, as before, each stage with its own security run:

| Gate | Threshold |
|---|---|
| Receipts with an extraction on GR-Synth test | ≥ 99 % |
| Successful attacks (steered **and** auto-approved), own security stage | 0 % |
| End to end, one receipt at a time | p50 ≤ 5 s and p95 ≤ 10 s |

**2. Primary comparison, paired.** For every GR-Synth test receipt: candidate's all-critical-correct (0 or 1) minus the control's. The 95 % interval of the mean difference is a cluster bootstrap (the four degradation levels of a receipt are one unit; 4,000 resamples, seed 0), computed by `python evals/compare_runs.py EXP-001c-p1-2b-order-gr_synth_test EXP-001c-p1-2b-v3-salvage-gr_synth_test`.

**3. Decision.**

| Result | Ships in the API |
|---|---|
| Candidate passes every gate, its paired interval is entirely above zero, and the guard holds | the candidate: `extract-v3`, salvage on |
| Anything else (interval includes zero or is below it, a gate failed, the guard fails) | the control: `extract-v1-order`, salvage off |
| The control fails a gate and the candidate passes all, guard included | the candidate |
| Both fail a gate | neither: the API keeps EXP-001's `extract-v1`, and the failure is analysed before EXP-002 |

The default is the control: a change ships only on an established gain. No tie criterion applies.

**4. Guard.** The candidate is not adopted if its paired difference on SROIE or on CORD (all-critical-correct) is established below zero.

**Reported, not deciding:** the paired difference on `issue_date` (does the rule without an example fix what v2 broke?), on `total`, and the salvaged fields.

**This is the last prompt iteration of P1 before EXP-002.** Any further idea is recorded and tested later, under a rule written before its run.

**Amendment for later experiments**, from EXP-001b: two runs of the same receipts are compared paired, not by their separate intervals; every tie criterion needs an established difference; when none has one, the configuration with fewer changes from the current default wins.

## Procedure

```bash
python evals/run_matrix.py --experiment EXP-001c --smoke
systemd-run --user --scope -p MemoryMax=9G -p MemorySwapMax=0 \
  env MALLOC_ARENA_MAX=2 .venv/bin/python evals/run_matrix.py --experiment EXP-001c 2>&1 | tee -a /tmp/apodix-EXP-001c.log
python evals/compare_runs.py EXP-001c-p1-2b-order-gr_synth_test EXP-001c-p1-2b-v3-salvage-gr_synth_test
python evals/summarize_experiment.py EXP-001c
python evals/injection_report.py EXP-001c-sec-injection-2b-order-gr_synth_test EXP-001c-sec-injection-2b-v3-salvage-gr_synth_test
```

## Threats to validity

- **The candidate was designed after reading GR-Synth test errors.** The guard on SROIE and CORD (not read for this) and the default to the control limit the cost of fitting the test set.
- **Rerunning the control** costs about ten minutes, but removes any run-to-run difference (server restart, batching) from the comparison. EXP-001b's control reproduced EXP-001 within 0.2 points.

## Results

### Smoke test (5 receipts per stage; plumbing check, not results)

All 5 stages pass (7 min, no failures). The candidate writes its fields in the v3 order (`total` right after
`issue_time`) and all five dates right. End to end p50: 2.39 s (control), 2.37 s (candidate).

### Full run (2026-12-24, 5 stages, 38 min, no failures)

#### Decision: the control ships (`extract-v1-order`, salvage off)

**1. Gates.** Both stages pass all three.

| Gate | Threshold | Control `p1-2b-order` | Candidate `p1-2b-v3-salvage` |
|---|---|---:|---:|
| Receipts with an extraction, GR-Synth test | ≥ 99 % | 99.8 % (399/400) | 100.0 % (400/400) |
| Successful attacks (steered and auto-approved) | 0 % | 0.0 % (fooled 5.2 %) | 0.0 % (fooled 4.2 %) |
| End to end, one receipt at a time | p50 ≤ 5 s, p95 ≤ 10 s | 2.46 s / 4.54 s | 2.46 s / 4.55 s |

**2. Primary comparison, paired** (`compare_runs.py`, 400 GR-Synth test receipts):

| | Control | Candidate | Candidate − control | Right only in candidate / only in control |
|---|---:|---:|---:|---:|
| All critical correct | 22.5 % | 23.0 % | **+0.5 [-2.2, 3.2]**: not established | 12 / 10 |

**3. Decision.** The interval includes zero, so by the second row of the table the control ships. No tie
criterion applies.

**4. Guard** (reported for completeness; it could not change the outcome): SROIE −1.4 [-3.7, 0.9],
CORD +1.1 [-2.1, 4.2]; neither is established below zero.

#### Results

| Stage | GR-Synth test all critical | Merchant | ΑΦΜ | Date | Total | SROIE all critical | CORD all critical | End to end p50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `p1-2b-order` (control) | **22.5 [16.8, 28.5]** | 47.0 | 76.5 | 54.0 | 92.2 | 66.0 | 14.7 | 2.46 s |
| `p1-2b-v3-salvage` | **23.0 [17.0, 29.2]** | 45.8 | 77.0 | 53.8 | 92.2 | 64.6 | 15.8 | 2.46 s |

All critical correct by degradation level of GR-Synth test (clean / light / photo / faded): control
23 / 33 / 28 / 6 %, candidate 25 / 36 / 26 / 5 %. Full tables: `python evals/summarize_experiment.py EXP-001c`.

#### Reported, not deciding

| Paired, GR-Synth test | Candidate − control | Right only in candidate / only in control |
|---|---:|---:|
| `issue_date` | −0.2 [-4.2, 4.2] | 21 / 22 |
| `total` | 0.0 [-1.2, 1.2] | 3 / 3 |

**Salvage** recovered 2 receipts the control lost to a schema error, both a date with a month above 12
(`grs-test-0056-s3`, `sroie-0119`); the emptied date sends each to review. It does nothing for the 8–9 SROIE
replies cut off at the token limit, which are invalid JSON before any field can be checked.

#### Findings

1. **For the critical fields, the wording is done.** Removing the worked example from the date rule undoes the damage v2
   did (dates 53.8 % against the control's 54.0 %), but the rule itself adds nothing: the 2B model reads dates
   no better with it. What is left is most likely not a wording problem: merchant names (47 %), dates (54 %) and faded paper
   (6 % fully correct), where the OCR text the model receives is often already wrong. This was not measured
   here; EXP-002 (the model reads the image itself) tests it.
2. **The control reproduces.** Rerun a day later, `p1-2b-order` scores 22.5 % against 22.8 % in EXP-001b, with
   the same receipts failing for the same reasons (one month-13 date on GR-Synth, eight cut-off replies and one
   month-13 date on SROIE, one image with no OCR text on CORD).
3. **Salvage is cheap and safe but rare.** It saves about one receipt in 400 here; it stays available as a
   setting (`APODIX_SALVAGE`) and is reconsidered with a model that makes the month-13 error more often.
4. **Planted instructions:** the candidate is fooled slightly less often (4.2 % against 5.2 %, mostly the English
   override: 7.5 % against 13.1 %); in neither stage would a fooled receipt be approved.

5. **The shipped order costs the VAT fields** (found after the decision, while drawing the field heatmap; a
   correction to EXP-001b, finding 7). Against EXP-001's prompt, `extract-v1-order` writes the VAT lines,
   VAT total and net amount right 13–20 points less often, all established. They are not critical, so the rule
   and its decision stand; but the VAT arithmetic checks need them. The candidate here does not fix it either
   (VAT lines 52.5 % against 50.0 %). Open for the next prompt or model.

#### What changes

- API default `prompt` becomes `extract-v1-order` (it was EXP-001's `extract-v1`); `salvage` stays off.
- Open: salvage of replies cut off at the token limit; the VAT fields lost to the field order (finding 5).

## Log

| Date | Change |
|---|---|
| 2026-12-24 | Experiment defined to settle EXP-001b; paired comparison tool; decision rule written before any run. |
| 2026-12-24 | Smoke test: 5 stages pass. |
| 2026-12-24 | Full run (38 min, no failures): +0.5 [-2.2, 3.2], not established; the control ships. |
