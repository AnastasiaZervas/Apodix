# Run `EXP-001-ocr-tesseract_lines-gr_synth_test`

- **Predictor:** `tesseract_lines`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `88a5dac54efc`
- **Created:** 2026-12-23T11:26:08+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 100 | 32.3 [30.2, 34.7] | 17.8 [14.5, 21.5] |
| 1 | 100 | 30.6 [28.6, 32.8] | 19.0 [15.8, 22.6] |
| 2 | 100 | 36.5 [34.3, 38.7] | 28.1 [25.5, 30.8] |
| 3 | 100 | 69.5 [66.5, 72.5] | 62.9 [59.1, 66.8] |
| **all** | 400 | **42.2 [40.2, 44.3]** | **32.0 [29.5, 34.7]** |

## Speed

- Latency per sample: p50 3.831 s, p95 6.111 s
- Throughput: 1.00 samples/s
- Errors: 0
