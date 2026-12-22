# Run `P0-tesseract_line-greek_lines`

- **Predictor:** `tesseract_line`
- **Dataset:** `greek_lines` (`fffoivos/greek-ocr-lines@996c88c6b1f8`), 2253 samples
- **Code:** `bb8a078977e6`
- **Created:** 2026-12-22T00:58:24+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Character error rate (lower is better)

Edits per 100 reference characters. Folded ignores case, accents and repeated spaces.

| Script class | Lines | CER | CER, folded |
|---|---:|---:|---:|
| cyrillic | 293 | 90.5 [89.3, 91.8] | 87.9 [86.7, 89.1] |
| furniture | 361 | 52.9 [48.4, 57.9] | 29.6 [26.0, 33.4] |
| greek_latin_cs | 218 | 9.8 [8.7, 11.0] | 6.3 [5.2, 7.4] |
| greek_mono | 421 | 13.7 [12.1, 15.4] | 8.6 [7.0, 10.3] |
| greek_poly | 721 | 13.3 [12.5, 14.2] | 9.1 [8.3, 10.0] |
| latin | 239 | 9.0 [7.7, 10.5] | 5.8 [4.6, 7.2] |
| **all** | 2253 | **25.7 [24.1, 27.3]** | **21.4 [19.7, 23.0]** |

## Speed

- Latency per sample: p50 0.207 s, p95 0.431 s
- Throughput: 52.51 samples/s
- Errors: 0
