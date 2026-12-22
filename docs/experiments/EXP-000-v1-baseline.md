# EXP-000: Apodix v1 baseline (P0)

| | |
|---|---|
| **Status** | Complete |
| **Date** | 2026-12-22 |
| **Code** | `bb8a078` (all runs clean, no uncommitted changes) |
| **Runs** | [`evals/reports/runs/P0-*`](../../evals/reports/runs/) |
| **Question** | How well does Apodix v1 read receipts, and where exactly does it fail? |

Apodix v1 is the Android app in [`v1-android/`](../../v1-android/). It runs Tesseract on the phone and then about 600 lines of hand-written rules. Its numbers are the bar every v2 pipeline has to clear. The failure analysis below decides what v2 must do differently.

## Setup

**System under test.** v1 was ported to Python one to one in [`backend/app/pipeline/strategies/regex_v1/`](../../backend/app/pipeline/strategies/regex_v1/):

- **Capture pipeline:** paper detection, perspective warp, upscale to 1600 px, Sauvola binarisation.
- **OCR:** Tesseract 5.3.0 with v1's own `ell`/`eng` models, LSTM engine, `--psm 3`.
- **Rules:** the `ReceiptParser` rules, with the brand lists generated from the Kotlin sources. A test fails if the two drift apart.

v1's bugs are kept on purpose (documented in `parser.py`), because the goal is to measure what v1 actually did.

**Ablations.** Two variants separate image, OCR and rule errors:

| Predictor | Image work | OCR | Rules |
|---|---|---|---|
| `regex_v1` | v1 scan | Tesseract | v1 |
| `regex_v1_raw` | none | Tesseract | v1 |
| `v1_rules_on_printed_text` | n/a | perfect (exact printed text) | v1 |

**Data.**

| Dataset | Samples | Scored fields |
|---|---|---|
| GR-SynthReceipts test (seed 2000) | 100 Greek receipts × 4 degradation levels = 400 | all 11 extraction fields |
| SROIE 2019 test | 347 scanned Malaysian receipts | merchant, date, total |
| CORD v2 test | 100 phone photos of Indonesian receipts | total, tax, items |
| Greek OCR lines, seal04 test | 2,253 printed text lines | character error rate (CER) |

**Architecture.** Everything runs on the CPU: no model server, no GPU.

```mermaid
flowchart LR
    data[("Datasets with ground truth<br/>GR-Synth test, SROIE, CORD, Greek lines")] -->|receipts| runner["run_eval.py<br/>12 worker processes"]
    runner -->|image| v1["Python port of v1<br/>scan · Tesseract 5.3 · ReceiptParser rules"]
    v1 -->|5 fields| runner
    runner -->|scores| reports[("evals/reports/runs/P0-*")]
```

**Data flow** of the three variants. Each one removes a stage, so the drop between them shows where v1 loses receipts:

```mermaid
flowchart LR
    img["Receipt photo"] --> scan["v1 scan step<br/>paper detection · warp · Sauvola"]
    scan --> tess["Tesseract<br/>ell+eng, --psm 3"]
    img -.->|regex_v1_raw: no scan step| tess
    tess --> rules["v1 rules<br/>brand lists · keywords · regex"]
    printed["Exact printed text"] -.->|v1_rules_on_printed_text: perfect OCR| rules
    rules --> out["5 fields:<br/>merchant · date · total · payment · items"]
    out --> score["Score against ground truth"]
```

**Statistics.** Intervals are 95 % bootstrap intervals with 2,000 resamples. On GR-Synth, the four degradation levels of a receipt are resampled together as one cluster. Differences between variants are paired, on the same images.

## Results

### Greek receipts (GR-SynthReceipts test, 400 images)

| Field | v1 (`regex_v1`) | v1 without its scan step | v1 rules, perfect OCR |
|---|---:|---:|---:|
| Merchant name | 14.8 [10.5, 19.2] | 26.5 [20.2, 32.5] | 59.0 [49.0, 68.0] |
| Date | 57.0 [54.5, 59.2] | 65.0 [62.5, 67.5] | 100.0 |
| Total | 50.0 [45.8, 54.0] | 52.8 [49.0, 56.5] | 100.0 |
| Payment method | 55.2 [51.2, 59.0] | 68.0 [64.0, 71.8] | 99.0 [97.0, 100.0] |
| Items (all lines right) | 0.2 [0.0, 0.8] | 0.2 [0.0, 0.8] | 2.0 [0.0, 5.0] |
| ΑΦΜ, time, ΜΑΡΚ, net, VAT, VAT analysis | 0 (not read) | 0 (not read) | 0 (not read) |
| **Merchant + date + total all correct** | **12.0 [8.2, 15.8]** | **16.2 [11.5, 21.0]** | **59.0 [49.0, 68.0]** |
| Every critical field correct (incl. ΑΦΜ) | 0.0 | 0.0 | 0.0 |

**Total correct by degradation level**, from a clean scan (0) to a faded, creased photo on a table (3):

| Level | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| v1 | 83 [75, 90] | 78 [69, 86] | 37 [27, 46] | 2 [0, 5] |
| v1 without scan step | 89 [82, 95] | 88 [81, 94] | 26 [17, 35] | 8 [3, 14] |

### Public receipt datasets

| Dataset | Merchant | Date | Total | All scored fields |
|---|---:|---:|---:|---:|
| SROIE (347) | 24.5 [19.9, 28.8] | 51.9 [46.7, 57.1] | 41.8 [36.6, 47.0] | 7.5 [4.9, 10.4] |
| CORD (100) | not annotated | not annotated | 0.0 | 0.0 |

### Tesseract on Greek text lines (CER, lower is better)

| Script | Lines | `--psm 3` (v1 setting) | `--psm 7` (single line) |
|---|---:|---:|---:|
| Modern Greek | 421 | 24.6 [20.7, 29.0] | **13.7 [12.1, 15.4]** |
| Greek–Latin mixed | 218 | 15.7 [12.6, 19.2] | 9.8 [8.7, 11.0] |
| Latin | 239 | 13.0 [10.2, 16.2] | 9.0 [7.7, 10.5] |
| Polytonic Greek | 721 | 39.6 [36.0, 43.1] | 13.3 [12.5, 14.2] |
| All 2,253 lines | | 39.8 [37.6, 41.9] | 25.7 [24.1, 27.3] |

Ignoring case and accents, the CER on modern Greek with `--psm 7` drops to 8.6 [7.0, 10.3].

## Findings

1. **v1 reads 5 of the 11 fields.** It never extracts the ΑΦΜ, time, ΜΑΡΚ, net amount, VAT total or VAT analysis. Those are exactly the fields the v2 validators use to check a receipt (ΑΦΜ checksum, VAT arithmetic). So no v1 result can ever be verified, and no receipt has every critical field right.
2. **Image and OCR cost about 47 points; the rules cost the other 41.** On the three fields v1 reads, perfect text gives 59 % fully correct receipts and real images give 12 %. The paired difference is +47.0 points [38.8, 55.5].
3. **The rules are brittle even on perfect text.** The merchant name is wrong on 41 % of receipts, because the brand list matches inside other words. The street «ΠΑΝΕΠΙΣΤΗΜΙΟΥ» becomes the shop «Πανεπιστήμιο», the item «ΧΑΡΤΙ ΚΟΥΖΙΝΑΣ» becomes «Κουζινικά», and generic words such as «ΤΑΒΕΡΝΑ» replace the real name. Items are found only in the layout the rules assume: mean item F1 is 0.62 for «name … price» lines and 0.00 for column and two-line layouts.
4. **On images, the total depends on one keyword surviving OCR.** When «ΠΛΗΡΩΤΕΟ» is read as «ΠΛΗΡΟΤΕΟ», v1 falls back to the largest amount on the receipt. That is usually the cash handed over, not the total. 60 % [55, 66] of v1's wrong values do not appear anywhere on the receipt, so they come from garbled OCR rather than from a wrong line.
5. **v1's scan step hurts more than it helps.** Overall it lowers merchant + date + total by 4.2 points [−7.5, −1.0]. Sauvola binarisation with v1's settings erases faded thermal ink: the total is right on 2 % of level-3 receipts. Its only benefit is flattening perspective at level 2 (+11 points [−1, 23]), and that is not significant.
6. **Degradation dominates.** The total is right on 83 % of clean scans and 2 % of faded photos. Robustness to fading and perspective is where v2 has the most to gain.
7. **v1 only understands euro amounts.** CORD scores 0 % because rupiah amounts («60.000», «11,000») never match v1's two-decimal pattern. This is a design limit, not an OCR failure; v2's schema-driven extraction has no such assumption.
8. **Tesseract is a weak Greek reader.** With v1's whole-page setting it gets a quarter of the characters wrong on modern Greek lines (CER 24.6); telling it the image is one line nearly halves that (13.7). Any OCR → LLM pipeline in v2 has to start from a better OCR, or from line-level reading.
9. **Speed.** On CPU with 12 parallel workers, v1 processes 4.3 receipts/s with its scan step and 10.2 without (p50 latency 2.2 s and 1.1 s).

## Threats to validity

- **Synthetic receipts.** GR-Synth receipts are cleaner than real ones: real fonts, but no paper texture or printer artefacts. Real-world accuracy is probably lower than reported here. A small set of real receipts (D5, kept private) would measure the gap.
- **Desktop Tesseract.** The app used Tesseract4Android; this port uses desktop Tesseract 5.3.0 with the same models. Small version differences are possible.
- **Manual corner adjustment.** In the app the user could adjust the detected corners before the warp; here the automatic detection is used as is.
- **Latency.** Latency was measured with 12 processes sharing one CPU, so per-request latency is inflated. Throughput is the comparable number.

## Implications for v2

- Extract all 11 fields, so that every result can be checked by the validators and given a confidence score.
- Measure every v2 pipeline at levels 2–3, where v1 collapses, not only on clean scans.
- Make no assumption about layout or currency format: read structure, not regular expressions.
- If an OCR → LLM pipeline (P1) uses Tesseract, use line-level segmentation. Also compare it against the GPU OCR models planned for P1.

## Reproduce

```bash
.venv/bin/python scripts/fetch_data.py && .venv/bin/python scripts/generate_gr_synth.py
.venv/bin/python evals/run_eval.py --strategy regex_v1 --dataset gr_synth_test --workers 12 --run-id P0-regex_v1-gr_synth_test
# likewise: regex_v1_raw and v1_rules_on_printed_text on gr_synth_test; regex_v1 on sroie and cord;
# tesseract and tesseract_line on greek_lines
```
