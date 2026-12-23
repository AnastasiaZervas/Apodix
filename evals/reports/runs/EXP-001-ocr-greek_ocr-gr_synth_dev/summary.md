# Run `EXP-001-ocr-greek_ocr-gr_synth_dev`

- **Predictor:** `greek_ocr`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `88a5dac54efc`
- **Created:** 2026-12-23T11:43:50+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 25 | 16.8 [14.0, 19.1] | 4.8 [2.6, 7.3] |
| 1 | 25 | 13.9 [11.4, 16.2] | 7.1 [3.7, 11.1] |
| 2 | 25 | 19.4 [17.6, 21.3] | 9.5 [6.9, 12.5] |
| 3 | 25 | 35.0 [31.5, 38.7] | 27.1 [23.1, 31.4] |
| **all** | 100 | **21.3 [19.8, 23.0]** | **12.1 [9.7, 14.8]** |

## Speed

- Latency per sample: p50 11.461 s, p95 19.742 s
- Throughput: 0.25 samples/s
- Errors: 0
