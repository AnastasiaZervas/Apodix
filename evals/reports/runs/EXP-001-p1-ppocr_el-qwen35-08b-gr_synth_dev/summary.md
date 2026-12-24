# Run `EXP-001-p1-ppocr_el-qwen35-08b-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:10:50+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 8.0 [3.0, 15.0] |
| Valid structured output | 99.0 [97.0, 100.0] |
| Invented a value for a field not on the receipt | 50.0 [0.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 48.5 [43.0, 53.8] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 32.0 [18.0, 47.0] | 42.5 [29.1, 56.1] | 100 |
| `merchant_vat_id` | 81.0 [74.0, 88.0] | 81.0 [74.0, 88.0] | 100 |
| `issue_date` | 35.0 [21.0, 51.0] | 35.0 [21.0, 51.0] | 100 |
| `issue_time` | 73.0 [58.0, 86.0] | 73.0 [58.0, 86.0] | 100 |
| `items` | 4.0 [0.0, 11.0] | 36.2 [26.4, 45.8] | 100 |
| `vat_breakdown` | 18.0 [9.0, 28.0] | 20.3 [10.7, 30.0] | 100 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 100 |
| `vat_total` | 7.0 [1.0, 14.0] | 7.0 [1.0, 14.0] | 100 |
| `total` | 80.0 [70.0, 89.0] | 80.0 [70.0, 89.0] | 100 |
| `payment_method` | 64.0 [44.0, 84.0] | 64.0 [44.0, 84.0] | 100 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.692 [0.641, 0.739] |
| The same, on values actually returned (missing fields excluded) | 0.688 [0.635, 0.736] |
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
| 0 | 25 | 16.0 [4.0, 32.0] | 84.0 [68.0, 96.0] |
| 1 | 25 | 8.0 [0.0, 20.0] | 92.0 [80.0, 100.0] |
| 2 | 25 | 0.0 [0.0, 0.0] | 80.0 [64.0, 96.0] |
| 3 | 25 | 8.0 [0.0, 20.0] | 64.0 [44.0, 84.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 16.7 [2.8, 30.6] | 75.0 [61.1, 91.7] |
| columns | 44 | 4.5 [0.0, 11.4] | 79.5 [63.6, 93.2] |
| twoline | 20 | 0.0 [0.0, 0.0] | 90.0 [80.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 6.9 [1.4, 13.9] | 79.2 [68.1, 88.9] |
| 42 | 28 | 10.7 [0.0, 25.0] | 82.1 [64.3, 96.4] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 18.8 [0.0, 37.5] | 87.5 [62.5, 100.0] |
| DejaVuSansMono.ttf | 36 | 13.9 [2.8, 25.0] | 75.0 [58.3, 91.7] |
| FreeMonoBold.ttf | 28 | 0.0 [0.0, 0.0] | 71.4 [57.1, 85.7] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 95.0 [85.0, 100.0] |

## Speed

- Latency per sample: p50 1.981 s, p95 5.350 s
- Throughput: 1.65 samples/s
- Errors: 1
