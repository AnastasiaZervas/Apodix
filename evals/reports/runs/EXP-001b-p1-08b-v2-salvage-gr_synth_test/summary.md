# Run `EXP-001b-p1-08b-v2-salvage-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T22:06:59+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 5.8 [2.2, 9.8] |
| Valid structured output | 99.8 [99.2, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 34.8 [32.3, 37.2] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 27.5 [21.2, 34.5] | 40.2 [34.0, 46.9] | 400 |
| `merchant_vat_id` | 72.0 [66.5, 77.0] | 72.0 [66.5, 77.0] | 400 |
| `issue_date` | 35.5 [28.5, 43.0] | 35.5 [28.5, 43.0] | 400 |
| `issue_time` | 65.4 [56.6, 72.8] | 65.4 [56.6, 72.8] | 364 |
| `items` | 3.2 [0.8, 6.2] | 30.5 [25.7, 35.0] | 400 |
| `vat_breakdown` | 28.0 [22.5, 34.2] | 29.0 [23.5, 35.0] | 400 |
| `net_total` | 0.5 [0.0, 1.2] | 0.5 [0.0, 1.2] | 400 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `total` | 92.5 [89.5, 95.2] | 92.5 [89.5, 95.2] | 400 |
| `payment_method` | 76.2 [67.5, 84.2] | 76.2 [67.5, 84.2] | 400 |
| `mydata_mark` | 2.5 [0.8, 4.4] | 2.5 [0.8, 4.4] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.615 [0.591, 0.636] |
| The same, on values actually returned (missing fields excluded) | 0.613 [0.589, 0.634] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 0.2 | 0.3 |
| 0.6 | 0.0 | 0.2 | 0.3 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 5.0 [1.0, 10.0] | 98.0 [95.0, 100.0] |
| 1 | 100 | 8.0 [3.0, 14.0] | 99.0 [97.0, 100.0] |
| 2 | 100 | 7.0 [2.0, 13.0] | 94.0 [89.0, 98.0] |
| 3 | 100 | 3.0 [0.0, 7.0] | 79.0 [70.0, 87.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 11.7 [3.1, 21.1] | 94.5 [89.8, 98.4] |
| columns | 120 | 5.8 [0.0, 14.2] | 89.2 [82.5, 95.0] |
| twoline | 152 | 0.7 [0.0, 2.0] | 93.4 [88.8, 97.4] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 3.9 [0.0, 10.0] | 92.8 [87.8, 97.2] |
| 42 | 220 | 7.3 [2.7, 12.7] | 92.3 [88.6, 95.5] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 12.1 [3.4, 22.4] | 94.8 [90.5, 98.3] |
| DejaVuSansMono.ttf | 108 | 2.8 [0.0, 8.3] | 92.6 [85.2, 98.1] |
| FreeMonoBold.ttf | 76 | 3.9 [0.0, 11.8] | 90.8 [82.9, 97.4] |
| NimbusMonoPS-Bold.otf | 100 | 3.0 [0.0, 8.0] | 91.0 [84.0, 97.0] |

## Speed

- Latency per sample: p50 1.549 s, p95 3.997 s
- Throughput: 2.09 samples/s
- Errors: 1
