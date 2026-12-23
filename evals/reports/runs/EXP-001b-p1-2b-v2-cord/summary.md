# Run `EXP-001b-p1-2b-v2-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:47:45+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 16.8 [9.5, 24.2] |
| Valid structured output | 99.0 [96.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 16.8 [9.5, 24.2] | 16.8 [9.5, 24.2] | 95 |
| `vat_total` | 20.0 [7.5, 32.5] | 20.0 [7.5, 32.5] | 40 |
| `items` | 11.2 [5.1, 18.4] | 17.5 [11.0, 24.4] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.301 [0.179, 0.442] |
| The same, on values actually returned (missing fields excluded) | 0.254 [0.131, 0.399] |
| Receipts auto-approved (coverage) | 23.2 [14.7, 31.6] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 27.8 [18.2, 38.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 14.3 | 29.5 | 30.4 |
| 0.6 | 14.3 | 29.5 | 30.4 |
| 0.7 | 0.0 | 23.2 | 27.8 |
| 0.75 | 0.0 | 23.2 | 27.8 |
| 0.8 | 0.0 | 23.2 | 27.8 |
| 0.9 | 0.0 | 23.2 | 27.8 |
| 1.0 | 0.0 | 23.2 | 27.8 |

## Speed

- Latency per sample: p50 1.112 s, p95 3.063 s
- Throughput: 2.84 samples/s
- Errors: 1
