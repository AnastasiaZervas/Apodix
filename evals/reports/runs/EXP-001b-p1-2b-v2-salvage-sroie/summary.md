# Run `EXP-001b-p1-2b-v2-salvage-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:59:06+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 61.7 [56.2, 66.6] |
| Valid structured output | 96.8 [94.8, 98.6] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 75.8 [70.9, 80.1] | 82.8 [78.9, 86.2] | 347 |
| `issue_date` | 85.6 [81.6, 89.0] | 85.6 [81.6, 89.0] | 347 |
| `total` | 82.4 [78.4, 86.5] | 82.4 [78.4, 86.5] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.718 [0.676, 0.759] |
| The same, on values actually returned (missing fields excluded) | 0.654 [0.615, 0.693] |
| Receipts auto-approved (coverage) | 14.7 [11.0, 18.4] |
| Auto-approved receipts that are fully correct (precision) | 88.2 [78.4, 96.2] |
| Wrong receipts approved anyway | 4.5 [1.4, 8.6] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 88.2 | 14.7 | 4.5 |
| 0.6 | 88.2 | 14.7 | 4.5 |
| 0.7 | 88.2 | 14.7 | 4.5 |
| 0.75 | 88.2 | 14.7 | 4.5 |
| 0.8 | 88.2 | 14.7 | 4.5 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.613 s, p95 3.688 s
- Throughput: 1.86 samples/s
- Errors: 11
