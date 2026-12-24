# Run `EXP-001-p1-tesseract_lines-qwen35-2b-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:38:12+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 25.1 [20.7, 29.7] |
| Valid structured output | 97.4 [95.7, 98.8] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 50.4 [45.2, 55.9] | 62.7 [57.8, 67.3] | 347 |
| `issue_date` | 70.3 [65.4, 74.9] | 70.3 [65.4, 74.9] | 347 |
| `total` | 49.0 [43.8, 54.2] | 49.0 [43.8, 54.2] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.753 [0.724, 0.780] |
| The same, on values actually returned (missing fields excluded) | 0.729 [0.699, 0.758] |
| Receipts auto-approved (coverage) | 10.1 [6.9, 13.3] |
| Auto-approved receipts that are fully correct (precision) | 77.1 [62.5, 90.2] |
| Wrong receipts approved anyway | 3.1 [1.1, 5.4] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 75.0 | 10.4 | 3.5 |
| 0.6 | 75.0 | 10.4 | 3.5 |
| 0.7 | 77.1 | 10.1 | 3.1 |
| 0.75 | 77.1 | 10.1 | 3.1 |
| 0.8 | 77.1 | 10.1 | 3.1 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.603 s, p95 3.746 s
- Throughput: 1.99 samples/s
- Errors: 9
