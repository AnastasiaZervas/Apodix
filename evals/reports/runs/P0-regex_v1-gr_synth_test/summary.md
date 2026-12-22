# Run `P0-regex_v1-gr_synth_test`

- **Predictor:** `regex_v1`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `bb8a078977e6`
- **Created:** 2026-12-22T00:59:57+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 0.0 [0.0, 0.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 0.0 [0.0, 0.0] |
| Wrong values that appear nowhere on the receipt | 60.4 [54.8, 66.2] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 14.8 [10.5, 19.2] | 25.6 [21.6, 29.8] | 400 |
| `merchant_vat_id` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `issue_date` | 57.0 [54.5, 59.2] | 57.0 [54.5, 59.2] | 400 |
| `issue_time` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |
| `items` | 0.2 [0.0, 0.8] | 6.4 [4.0, 9.2] | 400 |
| `vat_breakdown` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `total` | 50.0 [45.8, 54.0] | 50.0 [45.8, 54.0] | 400 |
| `payment_method` | 55.2 [51.2, 59.0] | 55.2 [51.2, 59.0] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 0.0 [0.0, 0.0] | 83.0 [75.0, 90.0] |
| 1 | 100 | 0.0 [0.0, 0.0] | 78.0 [69.0, 86.0] |
| 2 | 100 | 0.0 [0.0, 0.0] | 37.0 [27.0, 46.0] |
| 3 | 100 | 0.0 [0.0, 0.0] | 2.0 [0.0, 5.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 0.0 [0.0, 0.0] | 50.0 [43.8, 56.2] |
| columns | 120 | 0.0 [0.0, 0.0] | 47.5 [39.2, 55.8] |
| twoline | 152 | 0.0 [0.0, 0.0] | 52.0 [44.1, 58.6] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 0.0 [0.0, 0.0] | 50.0 [43.9, 56.1] |
| 42 | 220 | 0.0 [0.0, 0.0] | 50.0 [44.5, 55.5] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 0.0 [0.0, 0.0] | 48.3 [40.5, 56.0] |
| DejaVuSansMono.ttf | 108 | 0.0 [0.0, 0.0] | 57.4 [50.9, 63.9] |
| FreeMonoBold.ttf | 76 | 0.0 [0.0, 0.0] | 50.0 [42.1, 57.9] |
| NimbusMonoPS-Bold.otf | 100 | 0.0 [0.0, 0.0] | 44.0 [33.0, 54.0] |

## Speed

- Latency per sample: p50 2.247 s, p95 7.272 s
- Throughput: 4.31 samples/s
- Errors: 0
