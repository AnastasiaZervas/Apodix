# Run `EXP-001-p1-ppocr_el-qwen35-08b-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:17:33+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 16.8 [9.5, 24.2] |
| Valid structured output | 98.0 [95.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 16.8 [9.5, 24.2] | 16.8 [9.5, 24.2] | 95 |
| `vat_total` | 2.5 [0.0, 7.5] | 2.5 [0.0, 7.5] | 40 |
| `items` | 2.0 [0.0, 5.1] | 5.7 [1.9, 10.1] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.316 [0.263, 0.368] |
| The same, on values actually returned (missing fields excluded) | 0.307 [0.250, 0.361] |
| Receipts auto-approved (coverage) | 6.3 [2.1, 11.6] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 7.6 [2.4, 13.8] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 8.4 | 10.1 |
| 0.6 | 0.0 | 8.4 | 10.1 |
| 0.7 | 0.0 | 6.3 | 7.6 |
| 0.75 | 0.0 | 6.3 | 7.6 |
| 0.8 | 0.0 | 6.3 | 7.6 |
| 0.9 | 0.0 | 6.3 | 7.6 |
| 1.0 | 0.0 | 6.3 | 7.6 |

## Speed

- Latency per sample: p50 1.139 s, p95 2.586 s
- Throughput: 2.85 samples/s
- Errors: 2
