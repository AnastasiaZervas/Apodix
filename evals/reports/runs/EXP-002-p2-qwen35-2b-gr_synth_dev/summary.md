# Run `EXP-002-p2-qwen35-2b-gr_synth_dev`

- **Predictor:** `vlm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T15:52:00+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 33.0 [20.0, 46.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 0.0 [0.0, 0.0] |
| Wrong values that appear nowhere on the receipt | 33.6 [24.1, 44.0] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 63.0 [48.0, 77.0] | 80.9 [74.2, 86.9] | 100 |
| `merchant_vat_id` | 56.0 [40.0, 72.0] | 56.0 [40.0, 72.0] | 100 |
| `issue_date` | 90.0 [81.0, 97.0] | 90.0 [81.0, 97.0] | 100 |
| `issue_time` | 99.0 [97.0, 100.0] | 99.0 [97.0, 100.0] | 100 |
| `items` | 33.0 [22.0, 44.0] | 79.8 [69.7, 88.4] | 100 |
| `vat_breakdown` | 54.0 [38.0, 69.0] | 54.5 [39.0, 69.0] | 100 |
| `net_total` | 19.0 [7.0, 32.0] | 19.0 [7.0, 32.0] | 100 |
| `vat_total` | 37.0 [19.0, 55.0] | 37.0 [19.0, 55.0] | 100 |
| `total` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 100 |
| `payment_method` | 98.0 [95.0, 100.0] | 98.0 [95.0, 100.0] | 100 |
| `mydata_mark` | 94.6 [89.1, 98.9] | 94.6 [89.1, 98.9] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.747 [0.708, 0.784] |
| The same, on values actually returned (missing fields excluded) | 0.747 [0.708, 0.784] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 64.3 | 14.0 | 7.5 |
| 0.6 | 64.3 | 14.0 | 7.5 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 40.0 [20.0, 60.0] | 100.0 [100.0, 100.0] |
| 1 | 25 | 40.0 [20.0, 60.0] | 100.0 [100.0, 100.0] |
| 2 | 25 | 28.0 [12.0, 48.0] | 100.0 [100.0, 100.0] |
| 3 | 25 | 24.0 [8.0, 40.0] | 100.0 [100.0, 100.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 22.2 [2.8, 44.4] | 100.0 [100.0, 100.0] |
| columns | 44 | 36.4 [18.2, 54.5] | 100.0 [100.0, 100.0] |
| twoline | 20 | 45.0 [10.0, 80.0] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 33.3 [18.1, 48.6] | 100.0 [100.0, 100.0] |
| 42 | 28 | 32.1 [10.7, 57.1] | 100.0 [100.0, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 50.0 [12.5, 93.8] | 100.0 [100.0, 100.0] |
| DejaVuSansMono.ttf | 36 | 52.8 [33.3, 72.2] | 100.0 [100.0, 100.0] |
| FreeMonoBold.ttf | 28 | 14.3 [3.6, 28.6] | 100.0 [100.0, 100.0] |
| NimbusMonoPS-Bold.otf | 20 | 10.0 [0.0, 30.0] | 100.0 [100.0, 100.0] |

## Speed

- Latency per sample: p50 2.944 s, p95 4.593 s
- Throughput: 1.32 samples/s
- Errors: 0
