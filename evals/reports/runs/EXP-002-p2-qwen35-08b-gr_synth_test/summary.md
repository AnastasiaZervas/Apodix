# Run `EXP-002-p2-qwen35-08b-gr_synth_test`

- **Predictor:** `vlm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T15:36:03+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 25.2 [19.8, 31.2] |
| Valid structured output | 79.0 [72.2, 85.2] |
| Invented a value for a field not on the receipt | 31.9 [12.5, 52.8] |
| Wrong values that appear nowhere on the receipt | 20.2 [17.0, 23.2] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 37.5 [30.5, 44.2] | 53.3 [46.9, 59.4] | 400 |
| `merchant_vat_id` | 64.0 [57.0, 71.0] | 64.0 [57.0, 71.0] | 400 |
| `issue_date` | 64.2 [56.5, 71.8] | 64.2 [56.5, 71.8] | 400 |
| `issue_time` | 79.1 [72.3, 85.4] | 79.1 [72.3, 85.4] | 364 |
| `items` | 14.5 [9.2, 19.8] | 53.1 [46.7, 59.2] | 400 |
| `vat_breakdown` | 4.8 [2.2, 7.8] | 5.1 [2.6, 7.9] | 400 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `total` | 78.8 [72.0, 85.0] | 78.8 [72.0, 85.0] | 400 |
| `payment_method` | 57.0 [48.0, 65.5] | 57.0 [48.0, 65.5] | 400 |
| `mydata_mark` | 64.8 [58.2, 71.2] | 64.8 [58.2, 71.2] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.794 [0.757, 0.828] |
| The same, on values actually returned (missing fields excluded) | 0.626 [0.602, 0.650] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 100.0 | 0.8 | 0.0 |
| 0.6 | 100.0 | 0.8 | 0.0 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 38.0 [29.0, 48.0] | 85.0 [78.0, 92.0] |
| 1 | 100 | 34.0 [25.0, 44.0] | 86.0 [79.0, 92.0] |
| 2 | 100 | 21.0 [13.0, 29.0] | 80.0 [72.0, 87.0] |
| 3 | 100 | 8.0 [3.0, 14.0] | 64.0 [54.0, 73.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 21.1 [12.5, 30.5] | 80.5 [67.2, 91.4] |
| columns | 120 | 30.0 [20.0, 41.7] | 83.3 [73.3, 92.5] |
| twoline | 152 | 25.0 [15.8, 34.2] | 73.7 [62.5, 84.9] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 29.4 [21.1, 38.9] | 77.8 [67.8, 87.2] |
| 42 | 220 | 21.8 [15.0, 29.1] | 79.5 [70.5, 87.7] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 24.1 [14.7, 34.5] | 69.0 [55.2, 81.9] |
| DejaVuSansMono.ttf | 108 | 44.4 [33.3, 55.6] | 92.6 [87.0, 97.2] |
| FreeMonoBold.ttf | 76 | 14.5 [3.9, 26.3] | 76.3 [59.2, 92.1] |
| NimbusMonoPS-Bold.otf | 100 | 14.0 [7.0, 22.0] | 77.0 [63.0, 90.0] |

## Speed

- Latency per sample: p50 2.127 s, p95 4.452 s
- Throughput: 1.71 samples/s
- Errors: 84
