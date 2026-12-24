# Run `EXP-001c-p1-2b-order-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:16:54+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 22.5 [16.8, 28.5] |
| Valid structured output | 99.8 [99.2, 100.0] |
| Invented a value for a field not on the receipt | 95.8 [87.5, 100.0] |
| Wrong values that appear nowhere on the receipt | 40.2 [36.6, 43.7] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 47.0 [40.0, 54.2] | 70.3 [64.8, 75.6] | 400 |
| `merchant_vat_id` | 76.5 [72.5, 80.2] | 76.5 [72.5, 80.2] | 400 |
| `issue_date` | 54.0 [46.5, 61.5] | 54.0 [46.5, 61.5] | 400 |
| `issue_time` | 72.8 [65.1, 79.9] | 72.8 [65.1, 79.9] | 364 |
| `items` | 10.8 [6.2, 15.8] | 50.9 [46.0, 55.9] | 400 |
| `vat_breakdown` | 50.0 [44.5, 55.5] | 51.7 [46.4, 56.8] | 400 |
| `net_total` | 5.0 [2.0, 8.5] | 5.0 [2.0, 8.5] | 400 |
| `vat_total` | 39.0 [31.0, 47.2] | 39.0 [31.0, 47.2] | 400 |
| `total` | 92.2 [89.2, 94.8] | 92.2 [89.2, 94.8] | 400 |
| `payment_method` | 97.2 [95.0, 99.0] | 97.2 [95.0, 99.0] | 400 |
| `mydata_mark` | 57.1 [50.8, 63.2] | 57.1 [50.8, 63.2] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.720 [0.699, 0.741] |
| The same, on values actually returned (missing fields excluded) | 0.716 [0.696, 0.737] |
| Receipts auto-approved (coverage) | 3.0 [1.5, 4.8] |
| Auto-approved receipts that are fully correct (precision) | 66.7 [36.4, 91.7] |
| Wrong receipts approved anyway | 1.3 [0.3, 2.7] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 28.1 | 8.0 | 7.4 |
| 0.6 | 28.1 | 8.0 | 7.4 |
| 0.7 | 66.7 | 3.0 | 1.3 |
| 0.75 | 66.7 | 3.0 | 1.3 |
| 0.8 | 66.7 | 3.0 | 1.3 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 23.0 [15.0, 31.0] | 100.0 [100.0, 100.0] |
| 1 | 100 | 33.0 [24.0, 42.0] | 100.0 [100.0, 100.0] |
| 2 | 100 | 28.0 [19.0, 37.0] | 93.0 [88.0, 97.0] |
| 3 | 100 | 6.0 [2.0, 11.0] | 76.0 [67.0, 84.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 28.9 [18.8, 39.8] | 92.2 [86.7, 96.9] |
| columns | 120 | 18.3 [9.2, 28.3] | 90.0 [84.2, 95.0] |
| twoline | 152 | 20.4 [11.2, 29.6] | 94.1 [90.1, 97.4] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 24.4 [15.6, 34.4] | 95.0 [91.7, 97.8] |
| 42 | 220 | 20.9 [14.1, 28.2] | 90.0 [85.5, 94.1] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 31.0 [19.8, 43.1] | 91.4 [87.1, 95.7] |
| DejaVuSansMono.ttf | 108 | 31.5 [19.4, 44.4] | 95.4 [90.7, 99.1] |
| FreeMonoBold.ttf | 76 | 13.2 [3.9, 23.7] | 90.8 [84.2, 96.1] |
| NimbusMonoPS-Bold.otf | 100 | 10.0 [3.0, 19.0] | 91.0 [84.0, 97.0] |

## Speed

- Latency per sample: p50 1.990 s, p95 4.826 s
- Throughput: 1.72 samples/s
- Errors: 1
