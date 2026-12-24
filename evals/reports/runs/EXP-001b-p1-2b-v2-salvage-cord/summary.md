# Run `EXP-001b-p1-2b-v2-salvage-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:59:42+00:00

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
| `items` | 11.2 [5.1, 18.4] | 18.4 [11.8, 25.9] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.316 [0.193, 0.459] |
| The same, on values actually returned (missing fields excluded) | 0.267 [0.141, 0.410] |
| Receipts auto-approved (coverage) | 21.1 [13.7, 29.5] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 25.3 [16.2, 35.4] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 15.4 | 27.4 | 27.8 |
| 0.6 | 15.4 | 27.4 | 27.8 |
| 0.7 | 0.0 | 21.1 | 25.3 |
| 0.75 | 0.0 | 21.1 | 25.3 |
| 0.8 | 0.0 | 21.1 | 25.3 |
| 0.9 | 0.0 | 21.1 | 25.3 |
| 1.0 | 0.0 | 21.1 | 25.3 |

## Speed

- Latency per sample: p50 1.111 s, p95 3.071 s
- Throughput: 2.84 samples/s
- Errors: 1
