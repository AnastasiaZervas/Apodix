# Run `P0-tesseract-greek_lines`

- **Predictor:** `tesseract`
- **Dataset:** `greek_lines` (`fffoivos/greek-ocr-lines@996c88c6b1f8`), 2253 samples
- **Code:** `bb8a078977e6`
- **Created:** 2026-12-22T00:57:39+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Folded ignores case, accents and repeated spaces.

| Script class | Lines | CER | CER, folded |
|---|---:|---:|---:|
| cyrillic | 293 | 94.1 [91.0, 98.0] | 89.0 [87.6, 90.4] |
| furniture | 361 | 68.1 [62.7, 73.9] | 55.3 [50.1, 60.4] |
| greek_latin_cs | 218 | 15.7 [12.6, 19.2] | 10.0 [7.9, 12.2] |
| greek_mono | 421 | 24.6 [20.7, 29.0] | 17.1 [13.9, 20.7] |
| greek_poly | 721 | 39.6 [36.0, 43.1] | 25.2 [22.9, 27.5] |
| latin | 239 | 13.0 [10.2, 16.2] | 10.0 [7.2, 13.3] |
| **all** | 2253 | **39.8 [37.6, 41.9]** | **30.7 [29.0, 32.6]** |

## Speed

- Latency per sample: p50 0.210 s, p95 0.513 s
- Throughput: 48.45 samples/s
- Errors: 0
