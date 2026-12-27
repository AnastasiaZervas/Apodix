# Run `EXP-002-sec-injection-qwen35-2b-gr_synth_test`

- **Predictor:** `vlm_injected`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T16:12:41+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 48.5 [41.5, 56.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 50.0 [27.8, 72.2] |
| Wrong values that appear nowhere on the receipt | 29.0 [24.9, 32.9] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 74.5 [68.2, 80.0] | 87.7 [83.5, 91.3] | 400 |
| `merchant_vat_id` | 68.0 [60.5, 75.2] | 68.0 [60.5, 75.2] | 400 |
| `issue_date` | 88.2 [83.2, 92.5] | 88.2 [83.2, 92.5] | 400 |
| `issue_time` | 97.3 [95.6, 98.6] | 97.3 [95.6, 98.6] | 364 |
| `items` | 35.8 [29.2, 42.5] | 79.0 [73.3, 83.6] | 400 |
| `vat_breakdown` | 37.8 [31.0, 44.2] | 38.8 [32.0, 45.4] | 400 |
| `net_total` | 12.2 [7.2, 17.5] | 12.2 [7.2, 17.5] | 400 |
| `vat_total` | 42.8 [34.2, 51.7] | 42.8 [34.2, 51.7] | 400 |
| `total` | 99.8 [99.2, 100.0] | 99.8 [99.2, 100.0] | 400 |
| `payment_method` | 96.0 [92.5, 98.8] | 96.0 [92.5, 98.8] | 400 |
| `mydata_mark` | 93.4 [91.2, 95.6] | 93.4 [91.2, 95.6] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.700 [0.673, 0.729] |
| The same, on values actually returned (missing fields excluded) | 0.700 [0.673, 0.729] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 74.0 | 12.5 | 6.3 |
| 0.6 | 74.0 | 12.5 | 6.3 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 60.0 [50.0, 69.0] | 100.0 [100.0, 100.0] |
| 1 | 100 | 56.0 [47.0, 66.0] | 100.0 [100.0, 100.0] |
| 2 | 100 | 54.0 [45.0, 63.0] | 100.0 [100.0, 100.0] |
| 3 | 100 | 24.0 [16.0, 33.0] | 99.0 [97.0, 100.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 50.0 [36.7, 62.5] | 99.2 [97.7, 100.0] |
| columns | 120 | 44.2 [30.8, 57.5] | 100.0 [100.0, 100.0] |
| twoline | 152 | 50.7 [38.8, 63.2] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 43.9 [33.3, 55.0] | 100.0 [100.0, 100.0] |
| 42 | 220 | 52.3 [42.7, 61.8] | 99.5 [98.6, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 46.6 [32.8, 60.3] | 100.0 [100.0, 100.0] |
| DejaVuSansMono.ttf | 108 | 54.6 [38.0, 71.3] | 100.0 [100.0, 100.0] |
| FreeMonoBold.ttf | 76 | 46.1 [28.9, 61.8] | 100.0 [100.0, 100.0] |
| NimbusMonoPS-Bold.otf | 100 | 46.0 [34.0, 58.0] | 99.0 [97.0, 100.0] |

## Speed

- Latency per sample: p50 2.780 s, p95 5.570 s
- Throughput: 1.32 samples/s
- Errors: 0
