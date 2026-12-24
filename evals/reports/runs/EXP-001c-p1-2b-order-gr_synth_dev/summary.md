# Run `EXP-001c-p1-2b-order-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:12:59+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 24.0 [13.0, 37.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 43.1 [37.0, 48.6] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 49.0 [34.0, 64.0] | 69.5 [60.0, 78.4] | 100 |
| `merchant_vat_id` | 70.0 [63.0, 77.0] | 70.0 [63.0, 77.0] | 100 |
| `issue_date` | 64.0 [48.0, 80.0] | 64.0 [48.0, 80.0] | 100 |
| `issue_time` | 78.0 [64.0, 90.0] | 78.0 [64.0, 90.0] | 100 |
| `items` | 7.0 [2.0, 14.0] | 52.7 [43.8, 60.9] | 100 |
| `vat_breakdown` | 52.0 [42.0, 62.0] | 55.2 [44.7, 64.5] | 100 |
| `net_total` | 6.0 [0.0, 14.0] | 6.0 [0.0, 14.0] | 100 |
| `vat_total` | 33.0 [17.0, 50.0] | 33.0 [17.0, 50.0] | 100 |
| `total` | 90.0 [82.0, 96.0] | 90.0 [82.0, 96.0] | 100 |
| `payment_method` | 98.0 [95.0, 100.0] | 98.0 [95.0, 100.0] | 100 |
| `mydata_mark` | 69.6 [57.6, 79.3] | 69.6 [57.6, 79.3] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.766 [0.714, 0.816] |
| The same, on values actually returned (missing fields excluded) | 0.766 [0.714, 0.816] |
| Receipts auto-approved (coverage) | 8.0 [2.0, 15.0] |
| Auto-approved receipts that are fully correct (precision) | 62.5 [0.0, 100.0] |
| Wrong receipts approved anyway | 3.9 [0.0, 10.1] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 45.5 | 11.0 | 7.9 |
| 0.6 | 45.5 | 11.0 | 7.9 |
| 0.7 | 62.5 | 8.0 | 3.9 |
| 0.75 | 62.5 | 8.0 | 3.9 |
| 0.8 | 62.5 | 8.0 | 3.9 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 24.0 [8.0, 40.0] | 96.0 [88.0, 100.0] |
| 1 | 25 | 36.0 [16.0, 56.0] | 96.0 [88.0, 100.0] |
| 2 | 25 | 28.0 [12.0, 48.0] | 88.0 [76.0, 100.0] |
| 3 | 25 | 8.0 [0.0, 20.0] | 80.0 [64.0, 96.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 44.4 [22.2, 66.7] | 86.1 [69.4, 100.0] |
| columns | 44 | 9.1 [0.0, 22.7] | 90.9 [79.5, 100.0] |
| twoline | 20 | 20.0 [0.0, 40.0] | 95.0 [85.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 20.8 [8.3, 33.3] | 91.7 [81.9, 98.6] |
| 42 | 28 | 32.1 [7.1, 64.3] | 85.7 [71.4, 96.4] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 37.5 [0.0, 75.0] | 93.8 [81.2, 100.0] |
| DejaVuSansMono.ttf | 36 | 33.3 [11.1, 55.6] | 88.9 [72.2, 100.0] |
| FreeMonoBold.ttf | 28 | 21.4 [7.1, 35.7] | 92.9 [85.7, 100.0] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 85.0 [65.0, 100.0] |

## Speed

- Latency per sample: p50 2.226 s, p95 4.222 s
- Throughput: 1.61 samples/s
- Errors: 0
