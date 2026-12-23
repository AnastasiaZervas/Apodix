# Run `EXP-001b-p1-08b-v2-salvage-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T22:09:27+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 37.8 [32.9, 42.7] |
| Valid structured output | 99.1 [98.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 55.0 [49.6, 60.2] | 68.9 [64.1, 73.3] | 347 |
| `issue_date` | 70.9 [66.3, 75.5] | 70.9 [66.3, 75.5] | 347 |
| `total` | 85.3 [81.3, 89.0] | 85.3 [81.3, 89.0] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.576 [0.543, 0.610] |
| The same, on values actually returned (missing fields excluded) | 0.561 [0.529, 0.592] |
| Receipts auto-approved (coverage) | 0.9 [0.0, 2.0] |
| Auto-approved receipts that are fully correct (precision) | 100.0 [100.0, 100.0] |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 100.0 | 0.9 | 0.0 |
| 0.6 | 100.0 | 0.9 | 0.0 |
| 0.7 | 100.0 | 0.9 | 0.0 |
| 0.75 | 100.0 | 0.9 | 0.0 |
| 0.8 | 100.0 | 0.9 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.352 s, p95 3.095 s
- Throughput: 2.38 samples/s
- Errors: 3
