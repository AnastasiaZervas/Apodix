# Run `EXP-001-ocr-tesseract_lines-gr_synth_dev`

- **Predictor:** `tesseract_lines`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `88a5dac54efc`
- **Created:** 2026-12-23T11:19:26+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Whole receipts against the printed text; blank lines and spacing ignored. Content also folds case, accents and look-alike Greek/Latin capitals (Α/A, Ρ/P) and drops ruler lines (=====).

| Severity | Receipts | CER | CER, content |
|---|---:|---:|---:|
| 0 | 25 | 30.1 [26.4, 34.2] | 16.1 [10.6, 23.0] |
| 1 | 25 | 30.8 [27.1, 34.6] | 17.1 [11.1, 24.0] |
| 2 | 25 | 34.5 [31.4, 38.0] | 25.4 [21.3, 29.8] |
| 3 | 25 | 69.6 [65.1, 73.9] | 61.4 [56.0, 66.7] |
| **all** | 100 | **41.2 [38.3, 44.3]** | **30.0 [26.2, 34.5]** |

## Speed

- Latency per sample: p50 4.265 s, p95 7.245 s
- Throughput: 0.87 samples/s
- Errors: 0
