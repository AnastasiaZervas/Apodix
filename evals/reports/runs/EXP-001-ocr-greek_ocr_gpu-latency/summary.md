# Run `EXP-001-ocr-greek_ocr_gpu-latency`

- **Predictor:** `greek_ocr`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T20:19:25+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 10 | 17.2 [12.0, 21.7] | 7.5 [3.6, 11.9] |
| 1 | 10 | 12.8 [8.3, 17.5] | 10.1 [5.0, 15.7] |
| 2 | 10 | 17.0 [13.4, 20.9] | 12.2 [9.0, 15.3] |
| 3 | 10 | 33.3 [30.0, 37.2] | 25.0 [21.3, 28.9] |
| **all** | 40 | **20.1 [17.2, 23.1]** | **13.7 [11.2, 16.4]** |

## Speed

- Latency per sample: p50 0.248 s, p95 0.303 s
- Throughput: 4.04 samples/s
- Errors: 0
