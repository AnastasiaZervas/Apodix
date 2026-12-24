# Run `EXP-001-p1-ppocr_el-qwen35-2b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:58:41+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 11.0 [7.0, 15.5] |
| Valid structured output | 99.8 [99.2, 100.0] |
| Invented a value for a field not on the receipt | 90.3 [80.6, 98.6] |
| Wrong values that appear nowhere on the receipt | 56.9 [53.2, 60.6] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 46.2 [39.0, 53.8] | 69.5 [63.9, 74.9] | 400 |
| `merchant_vat_id` | 76.5 [72.5, 80.2] | 76.5 [72.5, 80.2] | 400 |
| `issue_date` | 55.8 [48.0, 63.2] | 55.8 [48.0, 63.2] | 400 |
| `issue_time` | 72.8 [65.1, 79.7] | 72.8 [65.1, 79.7] | 364 |
| `items` | 9.5 [5.5, 14.5] | 50.6 [45.6, 55.7] | 400 |
| `vat_breakdown` | 66.2 [62.5, 69.8] | 68.1 [64.6, 71.4] | 400 |
| `net_total` | 17.8 [12.0, 24.0] | 17.8 [12.0, 24.0] | 400 |
| `vat_total` | 57.2 [50.2, 64.0] | 57.2 [50.2, 64.0] | 400 |
| `total` | 51.7 [44.5, 58.5] | 51.7 [44.5, 58.5] | 400 |
| `payment_method` | 90.0 [85.2, 94.2] | 90.0 [85.2, 94.2] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.872 [0.853, 0.889] |
| The same, on values actually returned (missing fields excluded) | 0.870 [0.851, 0.888] |
| Receipts auto-approved (coverage) | 8.5 [4.8, 12.8] |
| Auto-approved receipts that are fully correct (precision) | 50.0 [26.3, 75.7] |
| Wrong receipts approved anyway | 4.8 [1.8, 8.2] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 28.8 | 14.8 | 11.8 |
| 0.6 | 28.8 | 14.8 | 11.8 |
| 0.7 | 50.0 | 8.5 | 4.8 |
| 0.75 | 50.0 | 8.5 | 4.8 |
| 0.8 | 50.0 | 8.5 | 4.8 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 13.0 [7.0, 20.0] | 65.0 [56.0, 74.0] |
| 1 | 100 | 19.0 [12.0, 27.0] | 65.0 [55.0, 74.0] |
| 2 | 100 | 8.0 [3.0, 14.0] | 43.0 [33.0, 53.0] |
| 3 | 100 | 4.0 [1.0, 8.0] | 34.0 [24.0, 43.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 11.7 [3.9, 21.1] | 45.3 [32.8, 57.8] |
| columns | 120 | 8.3 [2.5, 15.0] | 49.2 [37.5, 60.8] |
| twoline | 152 | 12.5 [5.9, 20.4] | 59.2 [48.0, 70.4] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 15.0 [7.2, 23.9] | 53.3 [43.9, 63.3] |
| 42 | 220 | 7.7 [4.1, 12.3] | 50.5 [40.0, 60.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 11.2 [4.3, 19.0] | 43.1 [30.2, 55.2] |
| DejaVuSansMono.ttf | 108 | 17.6 [8.3, 29.6] | 54.6 [40.7, 67.6] |
| FreeMonoBold.ttf | 76 | 10.5 [2.6, 21.1] | 51.3 [34.2, 68.4] |
| NimbusMonoPS-Bold.otf | 100 | 4.0 [0.0, 10.0] | 59.0 [46.0, 72.0] |

## Speed

- Latency per sample: p50 2.030 s, p95 4.934 s
- Throughput: 1.72 samples/s
- Errors: 1
