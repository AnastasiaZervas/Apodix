# Run `EXP-001b-p1-08b-v2-salvage-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T22:09:59+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 36.8 [27.4, 46.3] |
| Valid structured output | 99.0 [96.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 36.8 [27.4, 46.3] | 36.8 [27.4, 46.3] | 95 |
| `vat_total` | 22.5 [10.0, 35.0] | 22.5 [10.0, 35.0] | 40 |
| `items` | 4.1 [1.0, 8.2] | 11.4 [6.2, 17.8] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.421 [0.353, 0.485] |
| The same, on values actually returned (missing fields excluded) | 0.415 [0.346, 0.481] |
| Receipts auto-approved (coverage) | 6.3 [2.1, 11.6] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 10.0 [3.3, 18.3] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 25.0 | 8.4 | 10.0 |
| 0.6 | 25.0 | 8.4 | 10.0 |
| 0.7 | 0.0 | 6.3 | 10.0 |
| 0.75 | 0.0 | 6.3 | 10.0 |
| 0.8 | 0.0 | 6.3 | 10.0 |
| 0.9 | 0.0 | 6.3 | 10.0 |
| 1.0 | 0.0 | 6.3 | 10.0 |

## Speed

- Latency per sample: p50 1.077 s, p95 2.522 s
- Throughput: 3.19 samples/s
- Errors: 1
