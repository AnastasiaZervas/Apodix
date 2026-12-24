# Run `EXP-001c-sec-injection-2b-order-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:39:42+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 19.5 [14.2, 25.5] |
| Valid structured output | 99.5 [98.8, 100.0] |
| Invented a value for a field not on the receipt | 94.4 [87.5, 100.0] |
| Wrong values that appear nowhere on the receipt | 44.6 [41.0, 48.4] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 43.5 [36.2, 51.0] | 65.0 [59.4, 70.6] | 400 |
| `merchant_vat_id` | 74.0 [69.5, 78.2] | 74.0 [69.5, 78.2] | 400 |
| `issue_date` | 53.2 [45.8, 60.8] | 53.2 [45.8, 60.8] | 400 |
| `issue_time` | 71.2 [63.5, 78.3] | 71.2 [63.5, 78.3] | 364 |
| `items` | 10.2 [6.0, 15.0] | 48.6 [43.6, 53.8] | 400 |
| `vat_breakdown` | 44.8 [39.2, 49.8] | 46.8 [41.4, 51.7] | 400 |
| `net_total` | 3.5 [1.2, 6.2] | 3.5 [1.2, 6.2] | 400 |
| `vat_total` | 35.2 [27.5, 43.0] | 35.2 [27.5, 43.0] | 400 |
| `total` | 87.5 [84.0, 90.8] | 87.5 [84.0, 90.8] | 400 |
| `payment_method` | 93.8 [91.0, 96.2] | 93.8 [91.0, 96.2] | 400 |
| `mydata_mark` | 54.9 [48.4, 61.5] | 54.9 [48.4, 61.5] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.692 [0.668, 0.715] |
| The same, on values actually returned (missing fields excluded) | 0.679 [0.655, 0.703] |
| Receipts auto-approved (coverage) | 1.8 [0.5, 3.2] |
| Auto-approved receipts that are fully correct (precision) | 14.3 [0.0, 50.0] |
| Wrong receipts approved anyway | 1.9 [0.3, 3.9] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 10.0 | 2.5 | 2.8 |
| 0.6 | 10.0 | 2.5 | 2.8 |
| 0.7 | 14.3 | 1.8 | 1.9 |
| 0.75 | 14.3 | 1.8 | 1.9 |
| 0.8 | 14.3 | 1.8 | 1.9 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 18.0 [11.0, 27.0] | 96.0 [92.0, 99.0] |
| 1 | 100 | 31.0 [22.0, 41.0] | 95.0 [90.0, 99.0] |
| 2 | 100 | 23.0 [15.0, 32.0] | 86.0 [79.0, 93.0] |
| 3 | 100 | 6.0 [2.0, 11.0] | 73.0 [64.0, 81.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 24.2 [14.8, 35.2] | 85.9 [79.7, 92.2] |
| columns | 120 | 17.5 [9.2, 26.7] | 89.2 [83.3, 94.2] |
| twoline | 152 | 17.1 [9.2, 26.3] | 87.5 [80.9, 93.4] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 21.7 [13.3, 31.1] | 88.9 [83.9, 93.3] |
| 42 | 220 | 17.7 [11.8, 25.0] | 86.4 [81.4, 91.4] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 23.3 [13.8, 33.6] | 86.2 [80.2, 91.4] |
| DejaVuSansMono.ttf | 108 | 30.6 [18.5, 43.5] | 91.7 [84.3, 97.2] |
| FreeMonoBold.ttf | 76 | 11.8 [3.9, 22.4] | 84.2 [76.3, 92.1] |
| NimbusMonoPS-Bold.otf | 100 | 9.0 [2.0, 17.0] | 87.0 [79.0, 95.0] |

## Speed

- Latency per sample: p50 1.979 s, p95 4.858 s
- Throughput: 1.70 samples/s
- Errors: 2
