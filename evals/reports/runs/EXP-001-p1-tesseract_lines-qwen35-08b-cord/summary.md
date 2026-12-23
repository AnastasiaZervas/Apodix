# Run `EXP-001-p1-tesseract_lines-qwen35-08b-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:55:33+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 0.0 [0.0, 0.0] |
| Valid structured output | 87.0 [80.0, 93.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 95 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `items` | 0.0 [0.0, 0.0] | 1.4 [0.1, 3.2] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | n/a |
| The same, on values actually returned (missing fields excluded) | n/a |
| Receipts auto-approved (coverage) | 4.2 [1.1, 8.4] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 4.2 [1.1, 8.4] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 13.7 | 13.7 |
| 0.6 | 0.0 | 13.7 | 13.7 |
| 0.7 | 0.0 | 4.2 | 4.2 |
| 0.75 | 0.0 | 4.2 | 4.2 |
| 0.8 | 0.0 | 4.2 | 4.2 |
| 0.9 | 0.0 | 4.2 | 4.2 |
| 1.0 | 0.0 | 4.2 | 4.2 |

## Speed

- Latency per sample: p50 1.113 s, p95 8.829 s
- Throughput: 1.92 samples/s
- Errors: 13
