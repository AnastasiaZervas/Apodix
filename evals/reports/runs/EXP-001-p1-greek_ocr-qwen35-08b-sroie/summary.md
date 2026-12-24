# Run `EXP-001-p1-greek_ocr-qwen35-08b-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:06:09+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 34.3 [29.4, 38.9] |
| Valid structured output | 94.8 [92.2, 97.1] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 54.8 [49.9, 59.9] | 67.8 [63.1, 72.2] | 347 |
| `issue_date` | 76.7 [72.3, 81.0] | 76.7 [72.3, 81.0] | 347 |
| `total` | 67.7 [63.1, 72.6] | 67.7 [63.1, 72.6] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.660 [0.624, 0.692] |
| The same, on values actually returned (missing fields excluded) | 0.615 [0.582, 0.648] |
| Receipts auto-approved (coverage) | 4.3 [2.3, 6.6] |
| Auto-approved receipts that are fully correct (precision) | 66.7 [40.0, 90.9] |
| Wrong receipts approved anyway | 2.2 [0.4, 4.3] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 52.6 | 5.5 | 3.9 |
| 0.6 | 52.6 | 5.5 | 3.9 |
| 0.7 | 66.7 | 4.3 | 2.2 |
| 0.75 | 66.7 | 4.3 | 2.2 |
| 0.8 | 66.7 | 4.3 | 2.2 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.364 s, p95 5.180 s
- Throughput: 2.01 samples/s
- Errors: 18
