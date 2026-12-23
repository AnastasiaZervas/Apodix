# Run `EXP-001-ocr-greek_ocr_gpu-gr_synth_test`

- **Predictor:** `greek_ocr`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T20:16:36+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 100 | 18.3 [16.9, 19.7] | 5.1 [3.9, 6.4] |
| 1 | 100 | 14.2 [12.7, 15.7] | 9.6 [7.7, 11.8] |
| 2 | 100 | 19.1 [17.8, 20.5] | 11.6 [10.2, 13.1] |
| 3 | 100 | 35.2 [32.3, 38.8] | 27.1 [23.7, 31.2] |
| **all** | 400 | **21.7 [20.4, 23.1]** | **13.4 [11.9, 15.0]** |

## Speed

- Latency per sample: p50 0.205 s, p95 0.326 s
- Throughput: 4.60 samples/s
- Errors: 0
