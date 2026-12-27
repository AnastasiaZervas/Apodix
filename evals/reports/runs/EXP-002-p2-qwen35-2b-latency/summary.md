# Run `EXP-002-p2-qwen35-2b-latency`

- **Predictor:** `vlm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `1a05dfce53ea`
- **Created:** 2026-12-27T16:03:45+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 47.5 [30.0, 67.5] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 30.0 [22.1, 37.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 77.5 [62.5, 90.0] | 92.4 [89.1, 95.7] | 40 |
| `merchant_vat_id` | 77.5 [55.0, 92.5] | 77.5 [55.0, 92.5] | 40 |
| `issue_date` | 72.5 [57.5, 87.5] | 72.5 [57.5, 87.5] | 40 |
| `issue_time` | 95.0 [87.5, 100.0] | 95.0 [87.5, 100.0] | 40 |
| `items` | 22.5 [7.5, 40.0] | 82.5 [72.8, 91.1] | 40 |
| `vat_breakdown` | 47.5 [27.5, 67.5] | 52.5 [32.5, 71.2] | 40 |
| `net_total` | 7.5 [0.0, 17.5] | 7.5 [0.0, 17.5] | 40 |
| `vat_total` | 40.0 [10.0, 70.0] | 40.0 [10.0, 70.0] | 40 |
| `total` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 40 |
| `payment_method` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 40 |
| `mydata_mark` | 92.5 [85.0, 100.0] | 92.5 [85.0, 100.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.607 [0.553, 0.675] |
| The same, on values actually returned (missing fields excluded) | 0.607 [0.553, 0.675] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 75.0 | 10.0 | 4.8 |
| 0.6 | 75.0 | 10.0 | 4.8 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 60.0 [30.0, 90.0] | 100.0 [100.0, 100.0] |
| 1 | 10 | 70.0 [40.0, 100.0] | 100.0 [100.0, 100.0] |
| 2 | 10 | 50.0 [20.0, 80.0] | 100.0 [100.0, 100.0] |
| 3 | 10 | 10.0 [0.0, 30.0] | 100.0 [100.0, 100.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 33.3 [25.0, 50.0] | 100.0 [100.0, 100.0] |
| columns | 20 | 60.0 [35.0, 85.0] | 100.0 [100.0, 100.0] |
| twoline | 8 | 37.5 [0.0, 75.0] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 25.0 [25.0, 25.0] | 100.0 [100.0, 100.0] |
| 42 | 36 | 50.0 [30.6, 69.4] | 100.0 [100.0, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 50.0 [25.0, 81.2] | 100.0 [100.0, 100.0] |
| DejaVuSansMono.ttf | 8 | 37.5 [0.0, 75.0] | 100.0 [100.0, 100.0] |
| FreeMonoBold.ttf | 8 | 50.0 [25.0, 75.0] | 100.0 [100.0, 100.0] |
| NimbusMonoPS-Bold.otf | 8 | 50.0 [25.0, 75.0] | 100.0 [100.0, 100.0] |

## Speed

- Latency per sample: p50 2.387 s, p95 4.487 s
- Throughput: 0.38 samples/s
- Errors: 0
