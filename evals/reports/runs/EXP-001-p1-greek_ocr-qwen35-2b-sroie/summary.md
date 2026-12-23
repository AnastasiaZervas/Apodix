# Run `EXP-001-p1-greek_ocr-qwen35-2b-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:49:55+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 39.2 [34.3, 44.1] |
| Valid structured output | 96.8 [94.8, 98.6] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 65.7 [60.5, 70.6] | 73.8 [69.4, 78.0] | 347 |
| `issue_date` | 81.0 [76.7, 85.0] | 81.0 [76.7, 85.0] | 347 |
| `total` | 61.1 [55.9, 66.3] | 61.1 [55.9, 66.3] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.783 [0.752, 0.813] |
| The same, on values actually returned (missing fields excluded) | 0.755 [0.722, 0.785] |
| Receipts auto-approved (coverage) | 15.3 [11.5, 19.0] |
| Auto-approved receipts that are fully correct (precision) | 84.9 [74.0, 93.9] |
| Wrong receipts approved anyway | 3.8 [1.4, 6.6] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 83.3 | 15.6 | 4.3 |
| 0.6 | 83.3 | 15.6 | 4.3 |
| 0.7 | 84.9 | 15.3 | 3.8 |
| 0.75 | 84.9 | 15.3 | 3.8 |
| 0.8 | 84.9 | 15.3 | 3.8 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.594 s, p95 4.322 s
- Throughput: 1.84 samples/s
- Errors: 11
