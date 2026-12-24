# Run `EXP-001c-p1-2b-v3-salvage-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:31:47+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 64.6 [59.1, 69.5] |
| Valid structured output | 97.4 [95.7, 98.8] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 77.2 [72.3, 81.6] | 83.6 [79.7, 87.0] | 347 |
| `issue_date` | 87.6 [83.9, 90.8] | 87.6 [83.9, 90.8] | 347 |
| `total` | 86.2 [82.4, 89.6] | 86.2 [82.4, 89.6] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.695 [0.649, 0.740] |
| The same, on values actually returned (missing fields excluded) | 0.644 [0.599, 0.686] |
| Receipts auto-approved (coverage) | 14.4 [10.7, 18.2] |
| Auto-approved receipts that are fully correct (precision) | 94.0 [86.5, 100.0] |
| Wrong receipts approved anyway | 2.4 [0.0, 5.6] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 94.0 | 14.4 | 2.4 |
| 0.6 | 94.0 | 14.4 | 2.4 |
| 0.7 | 94.0 | 14.4 | 2.4 |
| 0.75 | 94.0 | 14.4 | 2.4 |
| 0.8 | 94.0 | 14.4 | 2.4 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.579 s, p95 3.596 s
- Throughput: 1.98 samples/s
- Errors: 9
