# Run `P0-v1_rules_on_printed_text-gr_synth_test`

- **Predictor:** `v1_rules_on_printed_text`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `bb8a078977e6`
- **Created:** 2026-12-22T01:00:42+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 0.0 [0.0, 0.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 0.0 [0.0, 0.0] |
| Wrong values that appear nowhere on the receipt | 26.8 [14.6, 41.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 59.0 [49.0, 68.0] | 69.2 [61.0, 77.2] | 400 |
| `merchant_vat_id` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `issue_date` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 400 |
| `issue_time` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |
| `items` | 2.0 [0.0, 5.0] | 19.7 [12.9, 27.3] | 400 |
| `vat_breakdown` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `total` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 400 |
| `payment_method` | 99.0 [97.0, 100.0] | 99.0 [97.0, 100.0] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| 1 | 100 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| 2 | 100 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| 3 | 100 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| columns | 120 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| twoline | 152 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| 42 | 220 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| DejaVuSansMono.ttf | 108 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| FreeMonoBold.ttf | 76 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| NimbusMonoPS-Bold.otf | 100 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |

## Speed

- Latency per sample: p50 0.097 s, p95 0.368 s
- Throughput: 93.49 samples/s
- Errors: 0
