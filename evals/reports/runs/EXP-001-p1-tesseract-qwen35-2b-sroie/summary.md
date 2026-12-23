# Run `EXP-001-p1-tesseract-qwen35-2b-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:27:06+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 27.1 [23.1, 31.7] |
| Valid structured output | 94.8 [92.5, 97.1] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 53.6 [48.4, 58.8] | 66.3 [61.7, 70.6] | 347 |
| `issue_date` | 71.2 [66.6, 75.8] | 71.2 [66.6, 75.8] | 347 |
| `total` | 51.0 [45.8, 56.2] | 51.0 [45.8, 56.2] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.752 [0.723, 0.781] |
| The same, on values actually returned (missing fields excluded) | 0.704 [0.673, 0.735] |
| Receipts auto-approved (coverage) | 8.6 [5.8, 11.8] |
| Auto-approved receipts that are fully correct (precision) | 73.3 [56.7, 88.2] |
| Wrong receipts approved anyway | 3.2 [1.2, 5.5] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 71.0 | 8.9 | 3.6 |
| 0.6 | 71.0 | 8.9 | 3.6 |
| 0.7 | 73.3 | 8.6 | 3.2 |
| 0.75 | 73.3 | 8.6 | 3.2 |
| 0.8 | 73.3 | 8.6 | 3.2 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.536 s, p95 3.239 s
- Throughput: 2.21 samples/s
- Errors: 18
