# Run `EXP-001-p1-greek_ocr-qwen35-08b-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:06:58+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 7.4 [3.2, 12.6] |
| Valid structured output | 90.0 [84.0, 95.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 7.4 [3.2, 12.6] | 7.4 [3.2, 12.6] | 95 |
| `vat_total` | 2.5 [0.0, 7.5] | 2.5 [0.0, 7.5] | 40 |
| `items` | 1.0 [0.0, 3.1] | 3.6 [1.2, 6.6] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.386 [0.341, 0.429] |
| The same, on values actually returned (missing fields excluded) | 0.344 [0.288, 0.400] |
| Receipts auto-approved (coverage) | 6.3 [2.1, 11.6] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 6.8 [2.2, 12.8] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 10.5 | 11.4 |
| 0.6 | 0.0 | 10.5 | 11.4 |
| 0.7 | 0.0 | 6.3 | 6.8 |
| 0.75 | 0.0 | 6.3 | 6.8 |
| 0.8 | 0.0 | 6.3 | 6.8 |
| 0.9 | 0.0 | 6.3 | 6.8 |
| 1.0 | 0.0 | 6.3 | 6.8 |

## Speed

- Latency per sample: p50 1.096 s, p95 8.685 s
- Throughput: 2.06 samples/s
- Errors: 10
