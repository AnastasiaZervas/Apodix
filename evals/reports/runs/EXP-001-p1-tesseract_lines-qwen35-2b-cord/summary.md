# Run `EXP-001-p1-tesseract_lines-qwen35-2b-cord`

- **Predictor:** `ocr_llm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:38:44+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 3.2 [0.0, 7.4] |
| Valid structured output | 96.0 [92.0, 99.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 3.2 [0.0, 7.4] | 3.2 [0.0, 7.4] | 95 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `items` | 1.0 [0.0, 3.1] | 2.9 [0.7, 5.9] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.540 [0.330, 0.904] |
| The same, on values actually returned (missing fields excluded) | 0.438 [0.205, 0.827] |
| Receipts auto-approved (coverage) | 8.4 [3.2, 13.7] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 8.7 [3.3, 14.4] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 7.7 | 13.7 | 13.0 |
| 0.6 | 7.7 | 13.7 | 13.0 |
| 0.7 | 0.0 | 8.4 | 8.7 |
| 0.75 | 0.0 | 8.4 | 8.7 |
| 0.8 | 0.0 | 8.4 | 8.7 |
| 0.9 | 0.0 | 8.4 | 8.7 |
| 1.0 | 0.0 | 8.4 | 8.7 |

## Speed

- Latency per sample: p50 0.969 s, p95 2.286 s
- Throughput: 3.26 samples/s
- Errors: 4
