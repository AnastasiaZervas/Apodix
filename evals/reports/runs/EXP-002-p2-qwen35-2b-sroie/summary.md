# Run `EXP-002-p2-qwen35-2b-sroie`

- **Predictor:** `vlm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T16:00:53+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 70.0 [65.1, 74.9] |
| Valid structured output | 97.4 [95.7, 98.8] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 82.4 [78.1, 86.2] | 84.9 [80.9, 88.3] | 347 |
| `issue_date` | 87.3 [83.6, 90.8] | 87.3 [83.6, 90.8] | 347 |
| `total` | 90.5 [87.6, 93.4] | 90.5 [87.6, 93.4] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.592 [0.531, 0.648] |
| The same, on values actually returned (missing fields excluded) | 0.502 [0.459, 0.541] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 78.7 | 27.1 | 19.2 |
| 0.6 | 78.7 | 27.1 | 19.2 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 2.204 s, p95 4.508 s
- Throughput: 1.46 samples/s
- Errors: 9
