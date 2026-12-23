# Run `EXP-001-p1-ppocr_el-qwen35-2b-sroie`

- **Predictor:** `ocr_llm`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T20:01:45+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 56.2 [50.7, 61.1] |
| Valid structured output | 97.1 [95.1, 98.6] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 78.7 [74.1, 82.7] | 84.8 [80.9, 88.1] | 347 |
| `issue_date` | 88.2 [84.4, 91.4] | 88.2 [84.4, 91.4] | 347 |
| `total` | 72.0 [67.1, 76.7] | 72.0 [67.1, 76.7] | 347 |

## Confidence

Per-field confidence on the critical fields (347 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.758 [0.716, 0.797] |
| The same, on values actually returned (missing fields excluded) | 0.723 [0.680, 0.764] |
| Receipts auto-approved (coverage) | 19.9 [15.9, 24.2] |
| Auto-approved receipts that are fully correct (precision) | 88.4 [80.3, 95.5] |
| Wrong receipts approved anyway | 5.3 [2.0, 9.2] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 88.4 | 19.9 | 5.3 |
| 0.6 | 88.4 | 19.9 | 5.3 |
| 0.7 | 88.4 | 19.9 | 5.3 |
| 0.75 | 88.4 | 19.9 | 5.3 |
| 0.8 | 88.4 | 19.9 | 5.3 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.592 s, p95 3.643 s
- Throughput: 1.91 samples/s
- Errors: 10
