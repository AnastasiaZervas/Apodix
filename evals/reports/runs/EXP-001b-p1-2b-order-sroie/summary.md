# Run `EXP-001b-p1-2b-order-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:35:13+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 66.0 [60.5, 70.9] |
| Valid structured output | 97.4 [95.7, 98.8] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 77.8 [73.2, 81.8] | 84.4 [80.7, 87.6] | 347 |
| `issue_date` | 88.5 [85.0, 91.6] | 88.5 [85.0, 91.6] | 347 |
| `total` | 86.5 [82.7, 89.9] | 86.5 [82.7, 89.9] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.681 [0.632, 0.727] |
| The same, on values actually returned (missing fields excluded) | 0.628 [0.581, 0.670] |
| Receipts auto-approved (coverage) | 14.4 [10.7, 18.2] |
| Auto-approved receipts that are fully correct (precision) | 94.0 [86.4, 100.0] |
| Wrong receipts approved anyway | 2.5 [0.0, 5.7] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 94.0 | 14.4 | 2.5 |
| 0.6 | 94.0 | 14.4 | 2.5 |
| 0.7 | 94.0 | 14.4 | 2.5 |
| 0.75 | 94.0 | 14.4 | 2.5 |
| 0.8 | 94.0 | 14.4 | 2.5 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.591 s, p95 3.459 s
- Throughput: 2.00 samples/s
- Errors: 9
