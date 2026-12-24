# Run `EXP-001-p1-ppocr_el-qwen35-2b-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:54:46+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 6.0 [1.0, 14.0] |
| Valid structured output | 99.0 [97.0, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 59.7 [53.7, 66.0] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 48.0 [34.0, 63.0] | 67.8 [58.1, 77.3] | 100 |
| `merchant_vat_id` | 71.0 [64.0, 78.0] | 71.0 [64.0, 78.0] | 100 |
| `issue_date` | 62.0 [46.0, 79.0] | 62.0 [46.0, 79.0] | 100 |
| `issue_time` | 77.0 [63.0, 89.0] | 77.0 [63.0, 89.0] | 100 |
| `items` | 7.0 [2.0, 14.0] | 51.1 [42.2, 59.4] | 100 |
| `vat_breakdown` | 62.0 [53.0, 71.0] | 62.8 [53.0, 71.8] | 100 |
| `net_total` | 10.0 [2.0, 19.0] | 10.0 [2.0, 19.0] | 100 |
| `vat_total` | 59.0 [46.0, 72.0] | 59.0 [46.0, 72.0] | 100 |
| `total` | 38.0 [23.0, 53.0] | 38.0 [23.0, 53.0] | 100 |
| `payment_method` | 83.0 [71.0, 93.0] | 83.0 [71.0, 93.0] | 100 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.906 [0.866, 0.938] |
| The same, on values actually returned (missing fields excluded) | 0.904 [0.862, 0.937] |
| Receipts auto-approved (coverage) | 6.0 [1.0, 13.0] |
| Auto-approved receipts that are fully correct (precision) | 16.7 [0.0, 100.0] |
| Wrong receipts approved anyway | 5.3 [0.0, 13.3] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 10.0 | 10.0 | 9.6 |
| 0.6 | 10.0 | 10.0 | 9.6 |
| 0.7 | 16.7 | 6.0 | 5.3 |
| 0.75 | 16.7 | 6.0 | 5.3 |
| 0.8 | 16.7 | 6.0 | 5.3 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 4.0 [0.0, 12.0] | 44.0 [24.0, 64.0] |
| 1 | 25 | 8.0 [0.0, 20.0] | 40.0 [20.0, 60.0] |
| 2 | 25 | 8.0 [0.0, 20.0] | 40.0 [20.0, 60.0] |
| 3 | 25 | 4.0 [0.0, 12.0] | 28.0 [12.0, 48.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 11.1 [0.0, 27.8] | 38.9 [13.9, 66.7] |
| columns | 44 | 2.3 [0.0, 6.8] | 38.6 [15.9, 61.4] |
| twoline | 20 | 5.0 [0.0, 15.0] | 35.0 [5.0, 70.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 6.9 [0.0, 16.7] | 38.9 [22.2, 56.9] |
| 42 | 28 | 3.6 [0.0, 10.7] | 35.7 [7.1, 64.3] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 0.0 [0.0, 0.0] | 18.8 [0.0, 56.2] |
| DejaVuSansMono.ttf | 36 | 13.9 [2.8, 33.3] | 38.9 [16.7, 63.9] |
| FreeMonoBold.ttf | 28 | 3.6 [0.0, 10.7] | 32.1 [7.1, 60.7] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 60.0 [30.0, 90.0] |

## Speed

- Latency per sample: p50 2.233 s, p95 4.520 s
- Throughput: 1.60 samples/s
- Errors: 1
