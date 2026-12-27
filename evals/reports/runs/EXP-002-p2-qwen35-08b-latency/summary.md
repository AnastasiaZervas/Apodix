# Run `EXP-002-p2-qwen35-08b-latency`

- **Predictor:** `vlm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T15:41:19+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 15.0 [5.0, 25.0] |
| Valid structured output | 90.0 [75.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 24.1 [15.4, 33.3] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 30.0 [10.0, 52.5] | 56.8 [46.5, 68.4] | 40 |
| `merchant_vat_id` | 75.0 [57.5, 90.0] | 75.0 [57.5, 90.0] | 40 |
| `issue_date` | 55.0 [35.0, 75.0] | 55.0 [35.0, 75.0] | 40 |
| `issue_time` | 87.5 [75.0, 100.0] | 87.5 [75.0, 100.0] | 40 |
| `items` | 7.5 [0.0, 17.5] | 51.0 [35.4, 68.0] | 40 |
| `vat_breakdown` | 5.0 [0.0, 15.0] | 5.0 [0.0, 15.0] | 40 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `total` | 90.0 [75.0, 100.0] | 90.0 [75.0, 100.0] | 40 |
| `payment_method` | 80.0 [55.0, 95.0] | 80.0 [55.0, 95.0] | 40 |
| `mydata_mark` | 75.0 [65.0, 85.0] | 75.0 [65.0, 85.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.690 [0.595, 0.773] |
| The same, on values actually returned (missing fields excluded) | 0.611 [0.556, 0.651] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | n/a | 0.0 | 0.0 |
| 0.6 | n/a | 0.0 | 0.0 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 20.0 [0.0, 50.0] | 90.0 [70.0, 100.0] |
| 1 | 10 | 40.0 [10.0, 70.0] | 90.0 [70.0, 100.0] |
| 2 | 10 | 0.0 [0.0, 0.0] | 90.0 [70.0, 100.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 90.0 [70.0, 100.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 8.3 [0.0, 25.0] | 83.3 [50.0, 100.0] |
| columns | 20 | 20.0 [5.0, 35.0] | 90.0 [70.0, 100.0] |
| twoline | 8 | 12.5 [0.0, 25.0] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 25.0 [25.0, 25.0] | 50.0 [50.0, 50.0] |
| 42 | 36 | 13.9 [2.8, 25.0] | 94.4 [83.3, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 25.0 [6.2, 43.8] | 87.5 [62.5, 100.0] |
| DejaVuSansMono.ttf | 8 | 12.5 [0.0, 25.0] | 100.0 [100.0, 100.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 75.0 [50.0, 100.0] |
| NimbusMonoPS-Bold.otf | 8 | 12.5 [0.0, 25.0] | 100.0 [100.0, 100.0] |

## Speed

- Latency per sample: p50 2.010 s, p95 3.699 s
- Throughput: 0.47 samples/s
- Errors: 4
