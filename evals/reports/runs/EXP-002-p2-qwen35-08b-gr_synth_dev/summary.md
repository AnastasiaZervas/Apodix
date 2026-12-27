# Run `EXP-002-p2-qwen35-08b-gr_synth_dev`

- **Predictor:** `vlm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T15:32:06+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 27.0 [16.0, 38.0] |
| Valid structured output | 91.0 [83.0, 98.0] |
| Invented a value for a field not on the receipt | 0.0 [0.0, 0.0] |
| Wrong values that appear nowhere on the receipt | 19.6 [13.4, 26.2] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 36.0 [25.0, 47.0] | 46.2 [36.0, 56.4] | 100 |
| `merchant_vat_id` | 72.0 [64.0, 80.0] | 72.0 [64.0, 80.0] | 100 |
| `issue_date` | 75.0 [61.0, 87.0] | 75.0 [61.0, 87.0] | 100 |
| `issue_time` | 90.0 [82.0, 97.0] | 90.0 [82.0, 97.0] | 100 |
| `items` | 11.0 [3.0, 20.0] | 54.1 [40.9, 67.1] | 100 |
| `vat_breakdown` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 100 |
| `net_total` | 1.0 [0.0, 3.0] | 1.0 [0.0, 3.0] | 100 |
| `vat_total` | 1.0 [0.0, 3.0] | 1.0 [0.0, 3.0] | 100 |
| `total` | 91.0 [83.0, 98.0] | 91.0 [83.0, 98.0] | 100 |
| `payment_method` | 57.0 [39.0, 75.0] | 57.0 [39.0, 75.0] | 100 |
| `mydata_mark` | 79.3 [69.6, 88.0] | 79.3 [69.6, 88.0] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.722 [0.654, 0.783] |
| The same, on values actually returned (missing fields excluded) | 0.638 [0.602, 0.667] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 1.0 | 1.4 |
| 0.6 | 0.0 | 1.0 | 1.4 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 40.0 [20.0, 60.0] | 100.0 [100.0, 100.0] |
| 1 | 25 | 48.0 [28.0, 68.0] | 100.0 [100.0, 100.0] |
| 2 | 25 | 12.0 [0.0, 24.0] | 84.0 [68.0, 96.0] |
| 3 | 25 | 8.0 [0.0, 20.0] | 80.0 [64.0, 96.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 33.3 [16.7, 50.0] | 83.3 [66.7, 100.0] |
| columns | 44 | 18.2 [2.3, 38.6] | 93.2 [81.8, 100.0] |
| twoline | 20 | 35.0 [15.0, 50.0] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 30.6 [16.7, 44.4] | 90.3 [80.6, 98.6] |
| 42 | 28 | 17.9 [3.6, 35.7] | 92.9 [78.6, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 31.2 [0.0, 75.0] | 100.0 [100.0, 100.0] |
| DejaVuSansMono.ttf | 36 | 27.8 [8.3, 47.2] | 83.3 [66.7, 100.0] |
| FreeMonoBold.ttf | 28 | 32.1 [14.3, 46.4] | 89.3 [75.0, 100.0] |
| NimbusMonoPS-Bold.otf | 20 | 15.0 [0.0, 35.0] | 100.0 [100.0, 100.0] |

## Speed

- Latency per sample: p50 2.408 s, p95 3.838 s
- Throughput: 1.59 samples/s
- Errors: 9
