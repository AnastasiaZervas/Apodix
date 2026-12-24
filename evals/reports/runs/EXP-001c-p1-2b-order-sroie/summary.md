# Run `EXP-001c-p1-2b-order-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:19:49+00:00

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
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.680 [0.631, 0.726] |
| The same, on values actually returned (missing fields excluded) | 0.627 [0.581, 0.669] |
| Receipts auto-approved (coverage) | 14.7 [11.0, 18.4] |
| Auto-approved receipts that are fully correct (precision) | 92.2 [83.7, 98.3] |
| Wrong receipts approved anyway | 3.4 [0.7, 7.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 92.2 | 14.7 | 3.4 |
| 0.6 | 92.2 | 14.7 | 3.4 |
| 0.7 | 92.2 | 14.7 | 3.4 |
| 0.75 | 92.2 | 14.7 | 3.4 |
| 0.8 | 92.2 | 14.7 | 3.4 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.583 s, p95 3.440 s
- Throughput: 2.01 samples/s
- Errors: 9
