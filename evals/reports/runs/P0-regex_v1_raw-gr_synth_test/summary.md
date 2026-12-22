# Run `P0-regex_v1_raw-gr_synth_test`

- **Predictor:** `regex_v1_raw`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `bb8a078977e6`
- **Created:** 2026-12-22T01:00:37+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 0.0 [0.0, 0.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 0.0 [0.0, 0.0] |
| Wrong values that appear nowhere on the receipt | 34.0 [28.1, 39.6] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 26.5 [20.2, 32.5] | 39.8 [34.2, 45.4] | 400 |
| `merchant_vat_id` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `issue_date` | 65.0 [62.5, 67.5] | 65.0 [62.5, 67.5] | 400 |
| `issue_time` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |
| `items` | 0.2 [0.0, 0.8] | 6.2 [3.8, 8.8] | 400 |
| `vat_breakdown` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `total` | 52.8 [49.0, 56.5] | 52.8 [49.0, 56.5] | 400 |
| `payment_method` | 68.0 [64.0, 71.8] | 68.0 [64.0, 71.8] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 0.0 [0.0, 0.0] | 89.0 [82.0, 95.0] |
| 1 | 100 | 0.0 [0.0, 0.0] | 88.0 [81.0, 94.0] |
| 2 | 100 | 0.0 [0.0, 0.0] | 26.0 [17.0, 35.0] |
| 3 | 100 | 0.0 [0.0, 0.0] | 8.0 [3.0, 14.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 0.0 [0.0, 0.0] | 57.0 [51.6, 62.5] |
| columns | 120 | 0.0 [0.0, 0.0] | 49.2 [41.7, 56.7] |
| twoline | 152 | 0.0 [0.0, 0.0] | 52.0 [45.4, 58.6] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 0.0 [0.0, 0.0] | 51.7 [45.6, 57.2] |
| 42 | 220 | 0.0 [0.0, 0.0] | 53.6 [48.6, 58.2] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 0.0 [0.0, 0.0] | 45.7 [37.9, 53.4] |
| DejaVuSansMono.ttf | 108 | 0.0 [0.0, 0.0] | 50.0 [43.5, 56.5] |
| FreeMonoBold.ttf | 76 | 0.0 [0.0, 0.0] | 61.8 [53.9, 69.7] |
| NimbusMonoPS-Bold.otf | 100 | 0.0 [0.0, 0.0] | 57.0 [50.0, 64.0] |

## Speed

- Latency per sample: p50 1.080 s, p95 2.533 s
- Throughput: 10.17 samples/s
- Errors: 0
