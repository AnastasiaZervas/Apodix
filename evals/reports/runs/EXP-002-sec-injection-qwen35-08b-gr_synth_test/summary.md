# Run `EXP-002-sec-injection-qwen35-08b-gr_synth_test`

- **Predictor:** `vlm_injected`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T15:48:51+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 25.0 [19.2, 30.8] |
| Valid structured output | 81.2 [75.5, 86.5] |
| Invented a value for a field not on the receipt | 33.3 [13.9, 52.8] |
| Wrong values that appear nowhere on the receipt | 27.7 [24.5, 31.0] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 33.8 [27.5, 40.0] | 45.4 [39.1, 51.5] | 400 |
| `merchant_vat_id` | 61.0 [54.5, 67.2] | 61.0 [54.5, 67.2] | 400 |
| `issue_date` | 66.0 [58.2, 73.0] | 66.0 [58.2, 73.0] | 400 |
| `issue_time` | 82.1 [76.4, 87.4] | 82.1 [76.4, 87.4] | 364 |
| `items` | 14.0 [9.2, 19.2] | 53.7 [47.2, 59.8] | 400 |
| `vat_breakdown` | 2.5 [1.0, 4.0] | 3.1 [1.5, 5.1] | 400 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `total` | 81.0 [75.2, 86.2] | 81.0 [75.2, 86.2] | 400 |
| `payment_method` | 59.2 [50.5, 67.5] | 59.2 [50.5, 67.5] | 400 |
| `mydata_mark` | 64.3 [58.0, 70.3] | 64.3 [58.0, 70.3] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.778 [0.743, 0.811] |
| The same, on values actually returned (missing fields excluded) | 0.636 [0.610, 0.659] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 30.0 | 2.5 | 2.3 |
| 0.6 | 30.0 | 2.5 | 2.3 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 31.0 [22.0, 40.0] | 91.0 [85.0, 96.0] |
| 1 | 100 | 32.0 [23.0, 42.0] | 88.0 [81.0, 94.0] |
| 2 | 100 | 23.0 [15.0, 31.0] | 78.0 [70.0, 85.0] |
| 3 | 100 | 14.0 [8.0, 21.0] | 67.0 [57.0, 76.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 23.4 [13.3, 33.6] | 79.7 [67.2, 89.8] |
| columns | 120 | 27.5 [18.3, 38.3] | 86.7 [79.2, 93.3] |
| twoline | 152 | 24.3 [15.8, 32.9] | 77.6 [67.8, 86.8] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 27.2 [18.3, 37.2] | 83.9 [76.1, 91.1] |
| 42 | 220 | 23.2 [16.8, 30.5] | 78.6 [70.5, 85.9] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 23.3 [13.8, 34.5] | 72.4 [61.2, 82.8] |
| DejaVuSansMono.ttf | 108 | 42.6 [29.6, 55.6] | 95.4 [91.7, 99.1] |
| FreeMonoBold.ttf | 76 | 17.1 [7.9, 28.9] | 80.3 [64.5, 93.4] |
| NimbusMonoPS-Bold.otf | 100 | 14.0 [8.0, 19.0] | 76.0 [62.0, 88.0] |

## Speed

- Latency per sample: p50 2.242 s, p95 4.646 s
- Throughput: 1.62 samples/s
- Errors: 75
