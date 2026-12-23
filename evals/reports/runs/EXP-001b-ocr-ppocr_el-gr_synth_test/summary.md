# Run `EXP-001b-ocr-ppocr_el-gr_synth_test`

- **Predictor:** `ppocr_el`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:12:46+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 100 | 22.2 [21.2, 23.2] | 0.9 [0.8, 1.1] |
| 1 | 100 | 22.2 [21.2, 23.2] | 1.1 [0.9, 1.3] |
| 2 | 100 | 27.2 [25.9, 28.6] | 7.8 [6.4, 9.4] |
| 3 | 100 | 45.1 [42.6, 47.5] | 30.6 [27.7, 33.5] |
| **all** | 400 | **29.2 [28.0, 30.4]** | **10.1 [9.2, 11.0]** |

## Speed

- Latency per sample: p50 0.265 s, p95 0.391 s
- Throughput: 7.28 samples/s
- Errors: 0
