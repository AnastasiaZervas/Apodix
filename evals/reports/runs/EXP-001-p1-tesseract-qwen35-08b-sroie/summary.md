# Run `EXP-001-p1-tesseract-qwen35-08b-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:43:39+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 25.9 [21.6, 30.8] |
| Valid structured output | 93.9 [91.4, 96.3] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 47.8 [42.7, 53.0] | 61.4 [56.7, 66.2] | 347 |
| `issue_date` | 68.6 [64.0, 73.5] | 68.6 [64.0, 73.5] | 347 |
| `total` | 57.6 [52.4, 62.5] | 57.6 [52.4, 62.5] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.676 [0.644, 0.706] |
| The same, on values actually returned (missing fields excluded) | 0.630 [0.598, 0.662] |
| Receipts auto-approved (coverage) | 2.3 [0.9, 4.0] |
| Auto-approved receipts that are fully correct (precision) | 62.5 [20.0, 100.0] |
| Wrong receipts approved anyway | 1.2 [0.0, 2.7] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 41.7 | 3.5 | 2.7 |
| 0.6 | 41.7 | 3.5 | 2.7 |
| 0.7 | 62.5 | 2.3 | 1.2 |
| 0.75 | 62.5 | 2.3 | 1.2 |
| 0.8 | 62.5 | 2.3 | 1.2 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.287 s, p95 3.354 s
- Throughput: 2.52 samples/s
- Errors: 21
