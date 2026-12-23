# Run `EXP-001-ocr-ppocr_el-gr_synth_dev`

- **Predictor:** `ppocr_el`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:21:51+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 25 | 21.1 [19.7, 22.5] | 1.1 [0.8, 1.4] |
| 1 | 25 | 21.0 [19.7, 22.5] | 1.3 [0.9, 1.6] |
| 2 | 25 | 26.5 [24.1, 29.1] | 9.0 [5.6, 12.6] |
| 3 | 25 | 47.8 [43.6, 52.0] | 35.2 [29.3, 41.0] |
| **all** | 100 | **29.1 [27.8, 30.5]** | **11.6 [9.7, 13.4]** |

## Speed

- Latency per sample: p50 0.372 s, p95 0.477 s
- Throughput: 5.10 samples/s
- Errors: 0
