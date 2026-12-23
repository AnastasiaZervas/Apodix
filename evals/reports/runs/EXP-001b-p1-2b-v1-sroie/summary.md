# Run `EXP-001b-p1-2b-v1-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:23:33+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 55.0 [49.6, 59.9] |
| Valid structured output | 97.1 [95.1, 98.6] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 78.7 [74.1, 82.7] | 84.8 [80.9, 88.1] | 347 |
| `issue_date` | 88.2 [84.4, 91.4] | 88.2 [84.4, 91.4] | 347 |
| `total` | 71.2 [66.3, 75.8] | 71.2 [66.3, 75.8] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.765 [0.723, 0.802] |
| The same, on values actually returned (missing fields excluded) | 0.731 [0.688, 0.770] |
| Receipts auto-approved (coverage) | 19.6 [15.6, 23.9] |
| Auto-approved receipts that are fully correct (precision) | 88.2 [79.3, 95.1] |
| Wrong receipts approved anyway | 5.1 [2.0, 9.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 88.2 | 19.6 | 5.1 |
| 0.6 | 88.2 | 19.6 | 5.1 |
| 0.7 | 88.2 | 19.6 | 5.1 |
| 0.75 | 88.2 | 19.6 | 5.1 |
| 0.8 | 88.2 | 19.6 | 5.1 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.595 s, p95 3.579 s
- Throughput: 1.91 samples/s
- Errors: 10
