# Run `EXP-002-p2-qwen35-2b-cord`

- **Predictor:** `vlm`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T16:01:52+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 34.7 [25.3, 44.2] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 34.7 [25.3, 44.2] | 34.7 [25.3, 44.2] | 95 |
| `vat_total` | 42.5 [27.5, 57.5] | 42.5 [27.5, 57.5] | 40 |
| `items` | 15.3 [8.2, 22.4] | 31.6 [23.7, 40.2] | 98 |

## Confidence

Per-field confidence on the critical fields (95 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.317 [0.212, 0.433] |
| The same, on values actually returned (missing fields excluded) | 0.317 [0.212, 0.433] |
| Receipts auto-approved (coverage) | 48.4 [37.9, 57.9] |
| Auto-approved receipts that are fully correct (precision) | 21.7 [10.6, 34.7] |
| Wrong receipts approved anyway | 58.1 [44.8, 69.6] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 21.7 | 48.4 | 58.1 |
| 0.6 | 21.7 | 48.4 | 58.1 |
| 0.7 | 21.7 | 48.4 | 58.1 |
| 0.75 | 21.7 | 48.4 | 58.1 |
| 0.8 | 21.7 | 48.4 | 58.1 |
| 0.9 | 21.7 | 48.4 | 58.1 |
| 1.0 | n/a | 0.0 | 0.0 |

## Speed

- Latency per sample: p50 2.079 s, p95 4.358 s
- Throughput: 1.72 samples/s
- Errors: 0
