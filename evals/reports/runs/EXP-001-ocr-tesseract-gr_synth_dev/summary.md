# Run `EXP-001-ocr-tesseract-gr_synth_dev`

- **Predictor:** `tesseract`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `88a5dac54efc`
- **Created:** 2026-12-23T11:14:11+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 25 | 29.4 [27.3, 31.3] | 7.7 [6.2, 9.3] |
| 1 | 25 | 28.5 [26.2, 30.8] | 7.9 [6.0, 9.9] |
| 2 | 25 | 56.7 [49.1, 64.7] | 43.2 [33.1, 54.0] |
| 3 | 25 | 95.8 [92.7, 98.2] | 93.7 [89.5, 97.2] |
| **all** | 100 | **52.6 [50.4, 54.5]** | **38.1 [35.2, 41.0]** |

## Speed

- Latency per sample: p50 0.696 s, p95 1.308 s
- Throughput: 5.50 samples/s
- Errors: 0
