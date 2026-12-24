# Run `EXP-001c-p1-2b-v3-salvage-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:24:52+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 25.0 [14.0, 38.0] |
| Valid structured output | 99.0 [97.0, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 41.1 [35.6, 46.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 49.0 [34.0, 64.0] | 69.5 [60.0, 78.4] | 100 |
| `merchant_vat_id` | 72.0 [66.0, 79.0] | 72.0 [66.0, 79.0] | 100 |
| `issue_date` | 60.0 [45.0, 76.0] | 60.0 [45.0, 76.0] | 100 |
| `issue_time` | 80.0 [67.0, 91.0] | 80.0 [67.0, 91.0] | 100 |
| `items` | 7.0 [2.0, 14.0] | 51.6 [41.9, 60.4] | 100 |
| `vat_breakdown` | 50.0 [39.0, 60.0] | 55.2 [45.1, 64.2] | 100 |
| `net_total` | 7.0 [0.0, 16.0] | 7.0 [0.0, 16.0] | 100 |
| `vat_total` | 34.0 [17.0, 52.0] | 34.0 [17.0, 52.0] | 100 |
| `total` | 89.0 [81.0, 96.0] | 89.0 [81.0, 96.0] | 100 |
| `payment_method` | 95.0 [91.0, 99.0] | 95.0 [91.0, 99.0] | 100 |
| `mydata_mark` | 66.3 [55.4, 77.2] | 66.3 [55.4, 77.2] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.787 [0.734, 0.839] |
| The same, on values actually returned (missing fields excluded) | 0.780 [0.727, 0.833] |
| Receipts auto-approved (coverage) | 6.0 [1.0, 12.0] |
| Auto-approved receipts that are fully correct (precision) | 83.3 [0.0, 100.0] |
| Wrong receipts approved anyway | 1.3 [0.0, 4.2] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 35.7 | 14.0 | 12.0 |
| 0.6 | 35.7 | 14.0 | 12.0 |
| 0.7 | 83.3 | 6.0 | 1.3 |
| 0.75 | 83.3 | 6.0 | 1.3 |
| 0.8 | 83.3 | 6.0 | 1.3 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 28.0 [12.0, 48.0] | 96.0 [88.0, 100.0] |
| 1 | 25 | 40.0 [20.0, 60.0] | 96.0 [88.0, 100.0] |
| 2 | 25 | 28.0 [12.0, 44.0] | 88.0 [76.0, 100.0] |
| 3 | 25 | 4.0 [0.0, 12.0] | 76.0 [60.0, 92.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 47.2 [25.0, 66.7] | 86.1 [69.4, 100.0] |
| columns | 44 | 9.1 [0.0, 20.5] | 88.6 [79.5, 97.7] |
| twoline | 20 | 20.0 [0.0, 40.0] | 95.0 [85.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 22.2 [9.7, 36.1] | 90.3 [80.6, 97.2] |
| 42 | 28 | 32.1 [7.1, 57.1] | 85.7 [71.4, 96.4] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 25.0 [0.0, 56.2] | 93.8 [81.2, 100.0] |
| DejaVuSansMono.ttf | 36 | 36.1 [16.7, 58.3] | 88.9 [72.2, 100.0] |
| FreeMonoBold.ttf | 28 | 21.4 [7.1, 35.7] | 89.3 [78.6, 96.4] |
| NimbusMonoPS-Bold.otf | 20 | 10.0 [0.0, 30.0] | 85.0 [65.0, 100.0] |

## Speed

- Latency per sample: p50 2.307 s, p95 4.272 s
- Throughput: 1.57 samples/s
- Errors: 1
