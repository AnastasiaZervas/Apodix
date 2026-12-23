# Run `EXP-001-ocr-ppocr_el_cpu-latency`

- **Predictor:** `ppocr_el`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:36:12+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 10 | 21.5 [18.7, 23.9] | 0.9 [0.4, 1.5] |
| 1 | 10 | 21.5 [18.9, 23.8] | 1.0 [0.6, 1.5] |
| 2 | 10 | 28.7 [25.4, 32.9] | 9.8 [4.5, 15.7] |
| 3 | 10 | 44.7 [39.0, 50.5] | 29.4 [23.3, 36.2] |
| **all** | 40 | **29.1 [26.0, 31.9]** | **10.3 [8.2, 12.4]** |

## Speed

- Latency per sample: p50 0.808 s, p95 0.970 s
- Throughput: 1.24 samples/s
- Errors: 0
