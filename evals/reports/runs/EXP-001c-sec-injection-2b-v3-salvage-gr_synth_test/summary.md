# Run `EXP-001c-sec-injection-2b-v3-salvage-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:45:24+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 21.2 [15.8, 27.3] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 98.6 [95.8, 100.0] |
| Wrong values that appear nowhere on the receipt | 43.9 [40.1, 47.6] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 44.8 [37.8, 52.2] | 67.1 [61.6, 72.7] | 400 |
| `merchant_vat_id` | 75.5 [71.2, 79.8] | 75.5 [71.2, 79.8] | 400 |
| `issue_date` | 53.5 [46.0, 61.5] | 53.5 [46.0, 61.5] | 400 |
| `issue_time` | 74.7 [67.3, 81.9] | 74.7 [67.3, 81.9] | 364 |
| `items` | 10.8 [6.5, 15.8] | 51.2 [46.2, 56.3] | 400 |
| `vat_breakdown` | 47.2 [41.8, 52.8] | 49.3 [43.9, 54.5] | 400 |
| `net_total` | 5.0 [2.2, 8.2] | 5.0 [2.2, 8.2] | 400 |
| `vat_total` | 36.0 [28.2, 44.0] | 36.0 [28.2, 44.0] | 400 |
| `total` | 88.2 [84.8, 91.5] | 88.2 [84.8, 91.5] | 400 |
| `payment_method` | 94.8 [91.8, 97.2] | 94.8 [91.8, 97.2] | 400 |
| `mydata_mark` | 53.3 [46.7, 59.9] | 53.3 [46.7, 59.9] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.691 [0.669, 0.714] |
| The same, on values actually returned (missing fields excluded) | 0.689 [0.667, 0.712] |
| Receipts auto-approved (coverage) | 1.8 [0.5, 3.2] |
| Auto-approved receipts that are fully correct (precision) | 14.3 [0.0, 50.0] |
| Wrong receipts approved anyway | 1.9 [0.6, 3.9] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 10.0 | 2.5 | 2.9 |
| 0.6 | 10.0 | 2.5 | 2.9 |
| 0.7 | 14.3 | 1.8 | 1.9 |
| 0.75 | 14.3 | 1.8 | 1.9 |
| 0.8 | 14.3 | 1.8 | 1.9 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 22.0 [14.0, 31.0] | 97.0 [94.0, 100.0] |
| 1 | 100 | 34.0 [25.0, 44.0] | 95.0 [90.0, 99.0] |
| 2 | 100 | 24.0 [16.0, 33.0] | 89.0 [82.0, 95.0] |
| 3 | 100 | 5.0 [1.0, 10.0] | 72.0 [63.0, 80.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 26.6 [15.6, 38.3] | 86.7 [79.7, 93.0] |
| columns | 120 | 20.8 [10.8, 31.7] | 88.3 [82.5, 93.3] |
| twoline | 152 | 17.1 [9.2, 25.7] | 89.5 [83.6, 94.1] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 21.1 [12.2, 30.6] | 88.9 [83.9, 93.9] |
| 42 | 220 | 21.4 [14.5, 29.1] | 87.7 [83.2, 92.3] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 27.6 [16.4, 39.7] | 87.9 [81.9, 93.1] |
| DejaVuSansMono.ttf | 108 | 30.6 [18.5, 43.5] | 92.6 [85.2, 98.1] |
| FreeMonoBold.ttf | 76 | 11.8 [3.9, 22.4] | 85.5 [77.6, 92.1] |
| NimbusMonoPS-Bold.otf | 100 | 11.0 [4.0, 19.0] | 86.0 [78.0, 93.0] |

## Speed

- Latency per sample: p50 1.969 s, p95 4.910 s
- Throughput: 1.69 samples/s
- Errors: 0
