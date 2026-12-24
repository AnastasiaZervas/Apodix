# Run `EXP-001-ocr-tesseract-latency`

- **Predictor:** `tesseract`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `525728d4bc07`
- **Created:** 2026-12-23T12:13:18+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 10 | 28.9 [25.2, 32.8] | 6.4 [5.2, 7.8] |
| 1 | 10 | 29.5 [25.7, 33.7] | 7.9 [5.6, 10.4] |
| 2 | 10 | 47.9 [43.7, 53.0] | 32.7 [27.6, 38.9] |
| 3 | 10 | 90.8 [83.4, 97.0] | 86.0 [75.2, 94.9] |
| **all** | 40 | **49.3 [47.0, 51.9]** | **33.3 [30.4, 35.6]** |

## Speed

- Latency per sample: p50 0.756 s, p95 1.211 s
- Throughput: 1.44 samples/s
- Errors: 0
