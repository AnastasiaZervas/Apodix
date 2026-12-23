# Run `EXP-001b-p1-2b-v1-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:25:48+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 0.0 [0.0, 0.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 49.2 [37.9, 60.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 30.0 [10.0, 52.5] | 51.3 [28.6, 72.7] | 40 |
| `merchant_vat_id` | 75.0 [65.0, 85.0] | 75.0 [65.0, 85.0] | 40 |
| `issue_date` | 42.5 [22.5, 62.5] | 42.5 [22.5, 62.5] | 40 |
| `issue_time` | 67.5 [42.5, 87.5] | 67.5 [42.5, 87.5] | 40 |
| `items` | 2.5 [0.0, 7.5] | 57.5 [46.5, 66.5] | 40 |
| `vat_breakdown` | 65.0 [52.5, 75.0] | 70.5 [64.5, 75.0] | 40 |
| `net_total` | 5.0 [0.0, 15.0] | 5.0 [0.0, 15.0] | 40 |
| `vat_total` | 55.0 [30.0, 77.5] | 55.0 [30.0, 77.5] | 40 |
| `total` | 60.0 [37.5, 80.0] | 60.0 [37.5, 80.0] | 40 |
| `payment_method` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 40 |
| `mydata_mark` | 77.5 [62.5, 90.0] | 77.5 [62.5, 90.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.806 [0.745, 0.864] |
| The same, on values actually returned (missing fields excluded) | 0.804 [0.743, 0.862] |
| Receipts auto-approved (coverage) | 7.5 [0.0, 15.0] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 7.5 [0.0, 15.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 10.0 | 10.0 |
| 0.6 | 0.0 | 10.0 | 10.0 |
| 0.7 | 0.0 | 7.5 | 7.5 |
| 0.75 | 0.0 | 7.5 | 7.5 |
| 0.8 | 0.0 | 7.5 | 7.5 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 0.0 [0.0, 0.0] | 60.0 [30.0, 90.0] |
| 1 | 10 | 0.0 [0.0, 0.0] | 70.0 [40.0, 100.0] |
| 2 | 10 | 0.0 [0.0, 0.0] | 60.0 [30.0, 90.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 50.0 [20.0, 80.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 0.0 [0.0, 0.0] | 50.0 [25.0, 100.0] |
| columns | 20 | 0.0 [0.0, 0.0] | 80.0 [65.0, 95.0] |
| twoline | 8 | 0.0 [0.0, 0.0] | 25.0 [0.0, 50.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| 42 | 36 | 0.0 [0.0, 0.0] | 55.6 [33.3, 77.8] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 0.0 [0.0, 0.0] | 75.0 [43.8, 100.0] |
| DejaVuSansMono.ttf | 8 | 0.0 [0.0, 0.0] | 25.0 [0.0, 50.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 62.5 [25.0, 100.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 62.5 [50.0, 75.0] |

## Speed

- Latency per sample: p50 2.316 s, p95 4.370 s
- Throughput: 0.42 samples/s
- Errors: 0
