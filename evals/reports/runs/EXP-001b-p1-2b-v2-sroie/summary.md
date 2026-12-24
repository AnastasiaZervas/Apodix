# Run `EXP-001b-p1-2b-v2-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:47:10+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 61.7 [56.5, 66.6] |
| Valid structured output | 96.5 [94.2, 98.3] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 75.8 [70.9, 80.1] | 82.5 [78.6, 86.0] | 347 |
| `issue_date` | 85.9 [81.8, 89.3] | 85.9 [81.8, 89.3] | 347 |
| `total` | 82.4 [78.4, 86.2] | 82.4 [78.4, 86.2] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.718 [0.675, 0.761] |
| The same, on values actually returned (missing fields excluded) | 0.649 [0.609, 0.690] |
| Receipts auto-approved (coverage) | 14.4 [10.7, 18.2] |
| Auto-approved receipts that are fully correct (precision) | 90.0 [80.4, 97.8] |
| Wrong receipts approved anyway | 3.8 [0.8, 7.5] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 90.0 | 14.4 | 3.8 |
| 0.6 | 90.0 | 14.4 | 3.8 |
| 0.7 | 90.0 | 14.4 | 3.8 |
| 0.75 | 90.0 | 14.4 | 3.8 |
| 0.8 | 90.0 | 14.4 | 3.8 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.620 s, p95 3.622 s
- Throughput: 1.93 samples/s
- Errors: 12
