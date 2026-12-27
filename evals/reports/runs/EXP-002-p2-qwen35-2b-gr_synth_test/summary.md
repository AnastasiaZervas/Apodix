# Run `EXP-002-p2-qwen35-2b-gr_synth_test`

- **Predictor:** `vlm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T15:56:53+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 48.0 [41.0, 55.2] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 48.6 [26.4, 70.8] |
| Wrong values that appear nowhere on the receipt | 29.1 [25.2, 32.8] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 76.8 [70.5, 82.5] | 89.6 [85.9, 92.7] | 400 |
| `merchant_vat_id` | 70.8 [63.5, 77.2] | 70.8 [63.5, 77.2] | 400 |
| `issue_date` | 84.8 [79.0, 89.8] | 84.8 [79.0, 89.8] | 400 |
| `issue_time` | 98.4 [97.0, 99.5] | 98.4 [97.0, 99.5] | 364 |
| `items` | 35.8 [29.0, 42.2] | 78.6 [73.4, 83.3] | 400 |
| `vat_breakdown` | 38.0 [30.8, 45.0] | 39.5 [32.4, 46.4] | 400 |
| `net_total` | 15.0 [9.8, 20.5] | 15.0 [9.8, 20.5] | 400 |
| `vat_total` | 44.0 [34.8, 53.0] | 44.0 [34.8, 53.0] | 400 |
| `total` | 99.8 [99.2, 100.0] | 99.8 [99.2, 100.0] | 400 |
| `payment_method` | 95.8 [92.2, 98.5] | 95.8 [92.2, 98.5] | 400 |
| `mydata_mark` | 94.0 [91.5, 95.9] | 94.0 [91.5, 95.9] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.696 [0.664, 0.729] |
| The same, on values actually returned (missing fields excluded) | 0.696 [0.664, 0.729] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 71.9 | 14.2 | 7.7 |
| 0.6 | 71.9 | 14.2 | 7.7 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 60.0 [51.0, 70.0] | 100.0 [100.0, 100.0] |
| 1 | 100 | 58.0 [48.0, 67.0] | 100.0 [100.0, 100.0] |
| 2 | 100 | 51.0 [41.0, 60.0] | 100.0 [100.0, 100.0] |
| 3 | 100 | 23.0 [15.0, 32.0] | 99.0 [97.0, 100.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 45.3 [33.6, 57.0] | 99.2 [97.7, 100.0] |
| columns | 120 | 48.3 [35.8, 60.8] | 100.0 [100.0, 100.0] |
| twoline | 152 | 50.0 [38.2, 62.5] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 45.0 [33.9, 56.7] | 100.0 [100.0, 100.0] |
| 42 | 220 | 50.5 [41.4, 59.5] | 99.5 [98.6, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 45.7 [31.9, 60.3] | 100.0 [100.0, 100.0] |
| DejaVuSansMono.ttf | 108 | 56.5 [41.7, 71.3] | 99.1 [97.2, 100.0] |
| FreeMonoBold.ttf | 76 | 38.2 [23.7, 51.3] | 100.0 [100.0, 100.0] |
| NimbusMonoPS-Bold.otf | 100 | 49.0 [37.0, 62.0] | 100.0 [100.0, 100.0] |

## Speed

- Latency per sample: p50 2.691 s, p95 5.374 s
- Throughput: 1.38 samples/s
- Errors: 0
