# Run `EXP-001-ocr-ppocr_el_cpu-gr_synth_dev`

- **Predictor:** `ppocr_el`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:25:20+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 25 | 21.1 [19.8, 22.5] | 1.1 [0.8, 1.4] |
| 1 | 25 | 21.0 [19.7, 22.5] | 1.2 [0.9, 1.6] |
| 2 | 25 | 26.6 [24.2, 29.2] | 9.0 [5.6, 12.6] |
| 3 | 25 | 48.0 [43.7, 52.2] | 35.4 [29.4, 41.4] |
| **all** | 100 | **29.2 [27.9, 30.6]** | **11.7 [9.7, 13.5]** |

## Speed

- Latency per sample: p50 2.252 s, p95 2.980 s
- Throughput: 1.32 samples/s
- Errors: 0
