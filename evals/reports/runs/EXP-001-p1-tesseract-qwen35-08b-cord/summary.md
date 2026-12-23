# Run `EXP-001-p1-tesseract-qwen35-08b-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:44:03+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 3.2 [0.0, 6.3] |
| Valid structured output | 72.0 [63.0, 81.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 3.2 [0.0, 6.3] | 3.2 [0.0, 6.3] | 95 |
| `vat_total` | 7.5 [0.0, 15.0] | 7.5 [0.0, 15.0] | 40 |
| `items` | 0.0 [0.0, 0.0] | 0.4 [0.0, 1.2] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.391 [0.346, 0.433] |
| The same, on values actually returned (missing fields excluded) | 0.296 [0.221, 0.364] |
| Receipts auto-approved (coverage) | 5.3 [1.1, 10.5] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 5.4 [1.1, 10.8] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 11.6 | 12.0 |
| 0.6 | 0.0 | 11.6 | 12.0 |
| 0.7 | 0.0 | 5.3 | 5.4 |
| 0.75 | 0.0 | 5.3 | 5.4 |
| 0.8 | 0.0 | 5.3 | 5.4 |
| 0.9 | 0.0 | 5.3 | 5.4 |
| 1.0 | 0.0 | 5.3 | 5.4 |

## Speed

- Latency per sample: p50 0.807 s, p95 2.150 s
- Throughput: 4.24 samples/s
- Errors: 28
