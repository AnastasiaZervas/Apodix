# Run `EXP-001-p1-greek_ocr-qwen35-2b-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:52:14+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 2.5 [0.0, 7.5] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 53.5 [45.7, 62.0] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 60.0 [40.0, 80.0] | 67.9 [50.0, 85.0] | 40 |
| `merchant_vat_id` | 80.0 [70.0, 90.0] | 80.0 [70.0, 90.0] | 40 |
| `issue_date` | 32.5 [10.0, 57.5] | 32.5 [10.0, 57.5] | 40 |
| `issue_time` | 65.0 [40.0, 85.0] | 65.0 [40.0, 85.0] | 40 |
| `items` | 15.0 [0.0, 32.5] | 64.2 [49.3, 77.4] | 40 |
| `vat_breakdown` | 65.0 [57.5, 72.5] | 71.0 [64.5, 77.0] | 40 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `vat_total` | 50.0 [30.0, 67.5] | 50.0 [30.0, 67.5] | 40 |
| `total` | 45.0 [25.0, 65.0] | 45.0 [25.0, 65.0] | 40 |
| `payment_method` | 97.5 [92.5, 100.0] | 97.5 [92.5, 100.0] | 40 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.862 [0.805, 0.919] |
| The same, on values actually returned (missing fields excluded) | 0.856 [0.795, 0.916] |
| Receipts auto-approved (coverage) | 7.5 [0.0, 22.5] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 7.7 [0.0, 23.1] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 10.0 | 10.3 |
| 0.6 | 0.0 | 10.0 | 10.3 |
| 0.7 | 0.0 | 7.5 | 7.7 |
| 0.75 | 0.0 | 7.5 | 7.7 |
| 0.8 | 0.0 | 7.5 | 7.7 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 10.0 [0.0, 30.0] | 30.0 [0.0, 60.0] |
| 1 | 10 | 0.0 [0.0, 0.0] | 50.0 [20.0, 80.0] |
| 2 | 10 | 0.0 [0.0, 0.0] | 50.0 [20.0, 80.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 50.0 [20.0, 80.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 0.0 [0.0, 0.0] | 16.7 [0.0, 50.0] |
| columns | 20 | 5.0 [0.0, 15.0] | 70.0 [55.0, 85.0] |
| twoline | 8 | 0.0 [0.0, 0.0] | 25.0 [25.0, 25.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 0.0 [0.0, 0.0] | 75.0 [75.0, 75.0] |
| 42 | 36 | 2.8 [0.0, 8.3] | 41.7 [22.2, 63.9] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 0.0 [0.0, 0.0] | 43.8 [12.5, 68.8] |
| DejaVuSansMono.ttf | 8 | 0.0 [0.0, 0.0] | 25.0 [25.0, 25.0] |
| FreeMonoBold.ttf | 8 | 12.5 [0.0, 25.0] | 37.5 [0.0, 75.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 75.0 [50.0, 100.0] |

## Speed

- Latency per sample: p50 2.429 s, p95 4.333 s
- Throughput: 0.42 samples/s
- Errors: 0
