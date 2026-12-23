# EXP-001c: settling the prompt of the first release

| | |
|---|---|
| **Status** | Defined 2026-12-24; decision rule fixed before any result |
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

### Full run

Pending.

## Log

| Date | Change |
|---|---|
| 2026-12-24 | Experiment defined to settle EXP-001b; paired comparison tool; decision rule written before any run. |
| 2026-12-24 | Smoke test: 5 stages pass. |
