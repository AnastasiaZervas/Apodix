# Run `EXP-001-p1-ppocr_el-qwen35-08b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:14:31+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 7.2 [3.8, 11.5] |
| Valid structured output | 97.0 [95.0, 98.8] |
| Invented a value for a field not on the receipt | 73.6 [52.8, 90.3] |
| Wrong values that appear nowhere on the receipt | 43.5 [40.5, 46.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 26.8 [20.2, 33.8] | 40.4 [34.0, 47.2] | 400 |
| `merchant_vat_id` | 80.8 [77.0, 84.2] | 80.8 [77.0, 84.2] | 400 |
| `issue_date` | 38.2 [31.2, 45.2] | 38.2 [31.2, 45.2] | 400 |
| `issue_time` | 67.3 [59.1, 74.7] | 67.3 [59.1, 74.7] | 364 |
| `items` | 2.8 [0.8, 5.2] | 28.1 [23.1, 32.8] | 400 |
| `vat_breakdown` | 20.0 [15.0, 25.5] | 21.4 [16.5, 26.8] | 400 |
| `net_total` | 0.2 [0.0, 0.8] | 0.2 [0.0, 0.8] | 400 |
| `vat_total` | 8.2 [5.0, 12.0] | 8.2 [5.0, 12.0] | 400 |
| `total` | 75.2 [69.2, 80.8] | 75.2 [69.2, 80.8] | 400 |
| `payment_method` | 74.8 [66.0, 82.5] | 74.8 [66.0, 82.5] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.713 [0.688, 0.738] |
| The same, on values actually returned (missing fields excluded) | 0.701 [0.675, 0.726] |
| Receipts auto-approved (coverage) | 1.0 [0.2, 2.0] |
| Auto-approved receipts that are fully correct (precision) | 25.0 [0.0, 100.0] |
| Wrong receipts approved anyway | 0.8 [0.0, 1.8] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 25.0 | 1.0 | 0.8 |
| 0.6 | 25.0 | 1.0 | 0.8 |
| 0.7 | 25.0 | 1.0 | 0.8 |
| 0.75 | 25.0 | 1.0 | 0.8 |
| 0.8 | 25.0 | 1.0 | 0.8 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 9.0 [4.0, 15.0] | 79.0 [70.0, 87.0] |
| 1 | 100 | 9.0 [4.0, 15.0] | 84.0 [77.0, 91.0] |
| 2 | 100 | 9.0 [4.0, 15.0] | 81.0 [73.0, 88.0] |
| 3 | 100 | 2.0 [0.0, 5.0] | 57.0 [47.0, 67.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 7.8 [1.6, 16.4] | 68.8 [57.8, 78.1] |
| columns | 120 | 10.8 [3.3, 20.8] | 73.3 [63.3, 82.5] |
| twoline | 152 | 3.9 [0.7, 7.9] | 82.2 [74.3, 89.5] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 5.0 [0.6, 11.1] | 76.1 [67.2, 84.4] |
| 42 | 220 | 9.1 [4.1, 14.5] | 74.5 [67.3, 81.8] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 12.9 [3.4, 24.1] | 83.6 [76.7, 90.5] |
| DejaVuSansMono.ttf | 108 | 6.5 [1.9, 12.0] | 68.5 [53.7, 81.5] |
| FreeMonoBold.ttf | 76 | 3.9 [0.0, 11.8] | 65.8 [55.3, 75.0] |
| NimbusMonoPS-Bold.otf | 100 | 4.0 [0.0, 9.0] | 80.0 [70.0, 89.0] |

## Speed

- Latency per sample: p50 1.703 s, p95 4.971 s
- Throughput: 1.83 samples/s
- Errors: 12
