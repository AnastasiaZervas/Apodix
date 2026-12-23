# Run `EXP-001-p1-tesseract-qwen35-2b-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:27:26+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 6.3 [2.1, 11.6] |
| Valid structured output | 73.0 [64.0, 81.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 6.3 [2.1, 11.6] | 6.3 [2.1, 11.6] | 95 |
| `vat_total` | 2.5 [0.0, 7.5] | 2.5 [0.0, 7.5] | 40 |
| `items` | 1.0 [0.0, 3.1] | 2.2 [0.3, 5.1] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.530 [0.360, 0.739] |
| The same, on values actually returned (missing fields excluded) | 0.286 [0.132, 0.482] |
| Receipts auto-approved (coverage) | 13.7 [7.4, 21.1] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 14.6 [7.7, 22.2] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 10.0 | 21.1 | 20.2 |
| 0.6 | 10.0 | 21.1 | 20.2 |
| 0.7 | 0.0 | 13.7 | 14.6 |
| 0.75 | 0.0 | 13.7 | 14.6 |
| 0.8 | 0.0 | 13.7 | 14.6 |
| 0.9 | 0.0 | 13.7 | 14.6 |
| 1.0 | 0.0 | 13.7 | 14.6 |

## Speed

- Latency per sample: p50 0.763 s, p95 2.244 s
- Throughput: 5.06 samples/s
- Errors: 27
