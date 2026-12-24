# Run `EXP-001c-p1-2b-v3-salvage-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:32:22+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 15.8 [8.4, 23.2] |
| Valid structured output | 99.0 [96.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 15.8 [8.4, 23.2] | 15.8 [8.4, 23.2] | 95 |
| `vat_total` | 15.0 [5.0, 27.5] | 15.0 [5.0, 27.5] | 40 |
| `items` | 9.2 [4.1, 15.3] | 16.3 [10.0, 23.4] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.340 [0.203, 0.494] |
| The same, on values actually returned (missing fields excluded) | 0.303 [0.166, 0.454] |
| Receipts auto-approved (coverage) | 25.3 [16.8, 34.7] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 30.0 [20.2, 40.2] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 16.7 | 31.6 | 31.2 |
| 0.6 | 16.7 | 31.6 | 31.2 |
| 0.7 | 0.0 | 25.3 | 30.0 |
| 0.75 | 0.0 | 25.3 | 30.0 |
| 0.8 | 0.0 | 25.3 | 30.0 |
| 0.9 | 0.0 | 25.3 | 30.0 |
| 1.0 | 0.0 | 25.3 | 30.0 |

## Speed

- Latency per sample: p50 1.109 s, p95 3.020 s
- Throughput: 2.90 samples/s
- Errors: 1
