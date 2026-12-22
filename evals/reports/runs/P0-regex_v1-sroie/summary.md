# Run `P0-regex_v1-sroie`

- **Predictor:** `regex_v1`
- **Dataset:** `sroie` (`rth/sroie-2019-v2@ede4bd3cd7e6`), 347 samples
- **Code:** `bb8a078977e6`
- **Created:** 2026-12-22T01:02:45+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 7.5 [4.9, 10.4] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | n/a |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 24.5 [19.9, 28.8] | 30.7 [26.2, 35.1] | 347 |
| `issue_date` | 51.9 [46.7, 57.1] | 51.9 [46.7, 57.1] | 347 |
| `total` | 41.8 [36.6, 47.0] | 41.8 [36.6, 47.0] | 347 |

## Speed

- Latency per sample: p50 3.446 s, p95 8.914 s
- Throughput: 2.85 samples/s
- Errors: 0
