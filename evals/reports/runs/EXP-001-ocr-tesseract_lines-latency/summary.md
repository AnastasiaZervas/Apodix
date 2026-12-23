# Run `EXP-001-ocr-tesseract_lines-latency`

- **Predictor:** `tesseract_lines`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `525728d4bc07`
- **Created:** 2026-12-23T12:16:14+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 10 | 32.5 [25.7, 39.5] | 18.7 [9.8, 30.2] |
| 1 | 10 | 32.2 [26.4, 38.2] | 21.8 [11.8, 32.9] |
| 2 | 10 | 36.1 [29.5, 43.7] | 26.0 [18.5, 35.2] |
| 3 | 10 | 68.6 [63.6, 74.2] | 62.4 [56.7, 68.3] |
| **all** | 40 | **42.3 [37.9, 47.4]** | **32.2 [26.5, 39.1]** |

## Speed

- Latency per sample: p50 4.148 s, p95 5.861 s
- Throughput: 0.24 samples/s
- Errors: 0
