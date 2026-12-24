# Run `EXP-001-ocr-tesseract-gr_synth_test`

- **Predictor:** `tesseract`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `88a5dac54efc`
- **Created:** 2026-12-23T11:15:18+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 100 | 29.5 [28.2, 31.0] | 7.0 [6.4, 7.8] |
| 1 | 100 | 29.1 [27.7, 30.5] | 7.3 [6.6, 8.2] |
| 2 | 100 | 53.2 [49.8, 56.7] | 37.7 [33.5, 42.0] |
| 3 | 100 | 92.9 [91.0, 94.6] | 89.1 [86.3, 91.6] |
| **all** | 400 | **51.2 [49.9, 52.6]** | **35.3 [33.9, 36.7]** |

## Speed

- Latency per sample: p50 0.674 s, p95 1.158 s
- Throughput: 6.01 samples/s
- Errors: 0
