# Run `EXP-001-p1-tesseract_lines-qwen35-08b-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:54:40+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 19.6 [15.6, 23.9] |
| Valid structured output | 93.1 [90.2, 95.7] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 38.9 [33.7, 44.1] | 56.6 [52.0, 61.2] | 347 |
| `issue_date` | 66.3 [61.4, 70.9] | 66.3 [61.4, 70.9] | 347 |
| `total` | 50.7 [45.5, 55.9] | 50.7 [45.5, 55.9] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.663 [0.631, 0.696] |
| The same, on values actually returned (missing fields excluded) | 0.621 [0.590, 0.652] |
| Receipts auto-approved (coverage) | 3.2 [1.4, 5.2] |
| Auto-approved receipts that are fully correct (precision) | 27.3 [0.0, 57.1] |
| Wrong receipts approved anyway | 2.9 [1.1, 5.1] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 23.1 | 3.7 | 3.6 |
| 0.6 | 23.1 | 3.7 | 3.6 |
| 0.7 | 27.3 | 3.2 | 2.9 |
| 0.75 | 27.3 | 3.2 | 2.9 |
| 0.8 | 27.3 | 3.2 | 2.9 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.358 s, p95 6.642 s
- Throughput: 1.97 samples/s
- Errors: 24
