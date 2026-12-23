# Run `EXP-001b-sec-injection-2b-v2-salvage-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T22:16:43+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 16.2 [11.2, 21.5] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 94.4 [87.5, 100.0] |
| Wrong values that appear nowhere on the receipt | 51.2 [48.1, 54.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 44.8 [37.5, 52.2] | 67.0 [61.3, 72.5] | 400 |
| `merchant_vat_id` | 75.2 [71.2, 79.2] | 75.2 [71.2, 79.2] | 400 |
| `issue_date` | 44.5 [37.0, 52.0] | 44.5 [37.0, 52.0] | 400 |
| `issue_time` | 72.8 [65.4, 79.7] | 72.8 [65.4, 79.7] | 364 |
| `items` | 10.5 [6.0, 15.5] | 50.3 [45.3, 55.2] | 400 |
| `vat_breakdown` | 51.0 [45.8, 56.0] | 54.6 [49.4, 59.3] | 400 |
| `net_total` | 1.2 [0.2, 2.5] | 1.2 [0.2, 2.5] | 400 |
| `vat_total` | 25.0 [18.5, 32.0] | 25.0 [18.5, 32.0] | 400 |
| `total` | 88.8 [85.0, 92.2] | 88.8 [85.0, 92.2] | 400 |
| `payment_method` | 94.8 [91.8, 97.2] | 94.8 [91.8, 97.2] | 400 |
| `mydata_mark` | 49.7 [43.1, 56.6] | 49.7 [43.1, 56.6] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.682 [0.657, 0.706] |
| The same, on values actually returned (missing fields excluded) | 0.672 [0.649, 0.696] |
| Receipts auto-approved (coverage) | 2.0 [0.8, 3.8] |
| Auto-approved receipts that are fully correct (precision) | 50.0 [14.3, 100.0] |
| Wrong receipts approved anyway | 1.2 [0.0, 2.9] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 21.1 | 4.8 | 4.5 |
| 0.6 | 21.1 | 4.8 | 4.5 |
| 0.7 | 50.0 | 2.0 | 1.2 |
| 0.75 | 50.0 | 2.0 | 1.2 |
| 0.8 | 50.0 | 2.0 | 1.2 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 14.0 [7.0, 21.0] | 94.0 [89.0, 98.0] |
| 1 | 100 | 24.0 [16.0, 33.0] | 97.0 [93.0, 100.0] |
| 2 | 100 | 21.0 [13.0, 29.0] | 90.0 [84.0, 96.0] |
| 3 | 100 | 6.0 [2.0, 11.0] | 74.0 [65.0, 82.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 24.2 [14.8, 34.4] | 89.8 [83.6, 95.3] |
| columns | 120 | 11.7 [4.2, 21.7] | 85.8 [77.5, 92.5] |
| twoline | 152 | 13.2 [5.9, 21.1] | 90.1 [84.9, 94.7] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 17.8 [10.0, 26.7] | 88.3 [83.3, 93.3] |
| 42 | 220 | 15.0 [9.1, 21.4] | 89.1 [84.1, 93.6] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 12.1 [6.0, 19.0] | 88.8 [83.6, 94.0] |
| DejaVuSansMono.ttf | 108 | 32.4 [20.4, 45.4] | 92.6 [85.2, 98.1] |
| FreeMonoBold.ttf | 76 | 6.6 [1.3, 13.2] | 86.8 [81.6, 92.1] |
| NimbusMonoPS-Bold.otf | 100 | 11.0 [3.0, 20.0] | 86.0 [76.0, 95.0] |

## Speed

- Latency per sample: p50 2.043 s, p95 4.885 s
- Throughput: 1.70 samples/s
- Errors: 0
