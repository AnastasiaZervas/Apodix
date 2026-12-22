# Run `P0-regex_v1-cord`

- **Predictor:** `regex_v1`
- **Dataset:** `cord` (`naver-clova-ix/cord-v2@7f0115a4b758`), 100 samples
- **Code:** `bb8a078977e6`
- **Created:** 2026-12-22T01:02:58+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 0.0 [0.0, 0.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 95 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `items` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 98 |

## Speed

- Latency per sample: p50 0.977 s, p95 2.563 s
- Throughput: 8.56 samples/s
- Errors: 0
