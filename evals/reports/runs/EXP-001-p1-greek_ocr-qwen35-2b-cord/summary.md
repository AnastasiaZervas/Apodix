# Run `EXP-001-p1-greek_ocr-qwen35-2b-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:50:31+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 2.1 [0.0, 5.3] |
| Valid structured output | 97.0 [93.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 2.1 [0.0, 5.3] | 2.1 [0.0, 5.3] | 95 |
| `vat_total` | 2.5 [0.0, 7.5] | 2.5 [0.0, 7.5] | 40 |
| `items` | 0.0 [0.0, 0.0] | 2.4 [0.6, 4.7] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.339 [0.288, 0.386] |
| The same, on values actually returned (missing fields excluded) | 0.262 [0.200, 0.324] |
| Receipts auto-approved (coverage) | 8.4 [3.2, 13.7] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 8.6 [3.2, 14.3] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 16.8 | 17.2 |
| 0.6 | 0.0 | 16.8 | 17.2 |
| 0.7 | 0.0 | 8.4 | 8.6 |
| 0.75 | 0.0 | 8.4 | 8.6 |
| 0.8 | 0.0 | 8.4 | 8.6 |
| 0.9 | 0.0 | 8.4 | 8.6 |
| 1.0 | 0.0 | 8.4 | 8.6 |

## Speed

- Latency per sample: p50 1.050 s, p95 2.948 s
- Throughput: 2.80 samples/s
- Errors: 3
