# Run `EXP-001-p1-ppocr_el-qwen35-2b-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T20:02:17+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 13.7 [7.4, 21.1] |
| Valid structured output | 99.0 [96.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 13.7 [7.4, 21.1] | 13.7 [7.4, 21.1] | 95 |
| `vat_total` | 5.0 [0.0, 12.5] | 5.0 [0.0, 12.5] | 40 |
| `items` | 4.1 [1.0, 8.2] | 7.4 [3.2, 12.0] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.271 [0.154, 0.411] |
| The same, on values actually returned (missing fields excluded) | 0.244 [0.130, 0.382] |
| Receipts auto-approved (coverage) | 25.3 [16.8, 34.7] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 29.3 [20.0, 39.8] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 6.9 | 30.5 | 32.9 |
| 0.6 | 6.9 | 30.5 | 32.9 |
| 0.7 | 0.0 | 25.3 | 29.3 |
| 0.75 | 0.0 | 25.3 | 29.3 |
| 0.8 | 0.0 | 25.3 | 29.3 |
| 0.9 | 0.0 | 25.3 | 29.3 |
| 1.0 | 0.0 | 25.3 | 29.3 |

## Speed

- Latency per sample: p50 1.016 s, p95 2.596 s
- Throughput: 3.14 samples/s
- Errors: 1
