# Run `EXP-001c-ocr-ppocr_el-latency`

- **Predictor:** `ppocr_el`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:10:11+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 10 | 21.5 [18.7, 23.9] | 0.9 [0.4, 1.5] |
| 1 | 10 | 21.5 [18.9, 23.8] | 1.0 [0.6, 1.5] |
| 2 | 10 | 28.7 [25.4, 32.7] | 9.7 [4.5, 15.6] |
| 3 | 10 | 44.5 [38.7, 50.5] | 29.3 [22.9, 36.3] |
| **all** | 40 | **29.0 [25.9, 31.8]** | **10.2 [8.1, 12.4]** |

## Speed

- Latency per sample: p50 0.148 s, p95 0.219 s
- Throughput: 6.47 samples/s
- Errors: 0
