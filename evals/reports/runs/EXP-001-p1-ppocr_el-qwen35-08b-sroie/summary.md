# Run `EXP-001-p1-ppocr_el-qwen35-08b-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:16:57+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 42.9 [37.8, 48.1] |
| Valid structured output | 97.4 [95.7, 98.8] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 55.0 [49.9, 60.2] | 68.5 [64.0, 73.0] | 347 |
| `issue_date` | 84.1 [80.4, 87.9] | 84.1 [80.4, 87.9] | 347 |
| `total` | 79.0 [74.6, 83.3] | 79.0 [74.6, 83.3] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.626 [0.589, 0.663] |
| The same, on values actually returned (missing fields excluded) | 0.595 [0.561, 0.628] |
| Receipts auto-approved (coverage) | 5.2 [3.2, 7.8] |
| Auto-approved receipts that are fully correct (precision) | 72.2 [50.0, 91.7] |
| Wrong receipts approved anyway | 2.5 [0.5, 5.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 61.9 | 6.1 | 4.0 |
| 0.6 | 61.9 | 6.1 | 4.0 |
| 0.7 | 72.2 | 5.2 | 2.5 |
| 0.75 | 72.2 | 5.2 | 2.5 |
| 0.8 | 72.2 | 5.2 | 2.5 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.334 s, p95 2.967 s
- Throughput: 2.41 samples/s
- Errors: 9
