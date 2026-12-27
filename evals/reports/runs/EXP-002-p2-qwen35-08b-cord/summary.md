# Run `EXP-002-p2-qwen35-08b-cord`

- **Predictor:** `vlm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T15:39:47+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 53.7 [44.2, 64.2] |
| Valid structured output | 98.0 [95.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 53.7 [44.2, 64.2] | 53.7 [44.2, 64.2] | 95 |
| `vat_total` | 35.0 [20.0, 50.0] | 35.0 [20.0, 50.0] | 40 |
| `items` | 14.3 [8.2, 21.4] | 41.9 [33.6, 50.4] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.404 [0.310, 0.505] |
| The same, on values actually returned (missing fields excluded) | 0.391 [0.298, 0.493] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | n/a | 0.0 | 0.0 |
| 0.6 | n/a | 0.0 | 0.0 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 1.722 s, p95 3.416 s
- Throughput: 1.93 samples/s
- Errors: 2
