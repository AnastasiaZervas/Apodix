# Run `EXP-001b-p1-2b-order-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:35:47+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 14.7 [8.4, 22.1] |
| Valid structured output | 99.0 [96.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 14.7 [8.4, 22.1] | 14.7 [8.4, 22.1] | 95 |
| `vat_total` | 17.5 [7.5, 30.0] | 17.5 [7.5, 30.0] | 40 |
| `items` | 7.1 [2.0, 13.3] | 14.5 [8.5, 21.2] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.310 [0.176, 0.467] |
| The same, on values actually returned (missing fields excluded) | 0.269 [0.136, 0.425] |
| Receipts auto-approved (coverage) | 26.3 [17.9, 35.8] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 30.9 [21.0, 41.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 13.3 | 31.6 | 32.1 |
| 0.6 | 13.3 | 31.6 | 32.1 |
| 0.7 | 0.0 | 26.3 | 30.9 |
| 0.75 | 0.0 | 26.3 | 30.9 |
| 0.8 | 0.0 | 26.3 | 30.9 |
| 0.9 | 0.0 | 26.3 | 30.9 |
| 1.0 | 0.0 | 26.3 | 30.9 |

## Speed

- Latency per sample: p50 1.082 s, p95 3.000 s
- Throughput: 2.97 samples/s
- Errors: 1
