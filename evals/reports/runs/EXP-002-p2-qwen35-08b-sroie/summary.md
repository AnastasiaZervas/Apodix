# Run `EXP-002-p2-qwen35-08b-sroie`

- **Predictor:** `vlm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T15:38:55+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 47.8 [42.7, 53.0] |
| Valid structured output | 93.1 [90.2, 95.7] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 82.7 [78.4, 86.5] | 85.2 [81.4, 88.6] | 347 |
| `issue_date` | 61.1 [55.9, 66.3] | 61.1 [55.9, 66.3] | 347 |
| `total` | 81.8 [77.5, 85.6] | 81.8 [77.5, 85.6] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.569 [0.521, 0.616] |
| The same, on values actually returned (missing fields excluded) | 0.433 [0.401, 0.467] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 45.5 | 3.2 | 3.3 |
| 0.6 | 45.5 | 3.2 | 3.3 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.771 s, p95 3.224 s
- Throughput: 2.04 samples/s
- Errors: 24
