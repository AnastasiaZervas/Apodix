# Run `EXP-001c-p1-2b-v3-salvage-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:28:49+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 23.0 [17.0, 29.2] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 40.8 [37.2, 44.2] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 45.8 [38.5, 53.2] | 70.8 [65.4, 76.1] | 400 |
| `merchant_vat_id` | 77.0 [73.0, 80.8] | 77.0 [73.0, 80.8] | 400 |
| `issue_date` | 53.8 [46.2, 61.5] | 53.8 [46.2, 61.5] | 400 |
| `issue_time` | 73.6 [65.9, 80.8] | 73.6 [65.9, 80.8] | 364 |
| `items` | 11.5 [7.0, 16.5] | 51.9 [46.9, 56.7] | 400 |
| `vat_breakdown` | 52.5 [47.0, 57.8] | 54.2 [49.0, 59.5] | 400 |
| `net_total` | 6.8 [3.2, 10.8] | 6.8 [3.2, 10.8] | 400 |
| `vat_total` | 39.5 [31.5, 48.0] | 39.5 [31.5, 48.0] | 400 |
| `total` | 92.2 [89.2, 95.0] | 92.2 [89.2, 95.0] | 400 |
| `payment_method` | 97.2 [95.0, 99.0] | 97.2 [95.0, 99.0] | 400 |
| `mydata_mark` | 55.2 [48.9, 61.5] | 55.2 [48.9, 61.5] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.725 [0.703, 0.748] |
| The same, on values actually returned (missing fields excluded) | 0.725 [0.703, 0.748] |
| Receipts auto-approved (coverage) | 5.2 [2.8, 8.0] |
| Auto-approved receipts that are fully correct (precision) | 52.4 [30.0, 76.2] |
| Wrong receipts approved anyway | 3.2 [1.2, 5.7] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 21.6 | 12.8 | 13.0 |
| 0.6 | 21.6 | 12.8 | 13.0 |
| 0.7 | 52.4 | 5.2 | 3.2 |
| 0.75 | 52.4 | 5.2 | 3.2 |
| 0.8 | 52.4 | 5.2 | 3.2 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 25.0 [17.0, 34.0] | 100.0 [100.0, 100.0] |
| 1 | 100 | 36.0 [27.0, 46.0] | 99.0 [97.0, 100.0] |
| 2 | 100 | 26.0 [18.0, 35.0] | 92.0 [86.0, 97.0] |
| 3 | 100 | 5.0 [1.0, 10.0] | 78.0 [70.0, 86.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 29.7 [18.8, 42.2] | 93.0 [87.5, 97.7] |
| columns | 120 | 20.0 [10.0, 30.8] | 90.0 [84.2, 95.0] |
| twoline | 152 | 19.7 [11.2, 28.9] | 93.4 [88.8, 97.4] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 22.8 [13.9, 32.2] | 95.0 [91.1, 98.3] |
| 42 | 220 | 23.2 [15.9, 31.4] | 90.0 [85.5, 94.1] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 32.8 [20.7, 45.7] | 92.2 [87.9, 96.6] |
| DejaVuSansMono.ttf | 108 | 31.5 [19.4, 44.4] | 96.3 [91.7, 100.0] |
| FreeMonoBold.ttf | 76 | 11.8 [3.9, 22.4] | 92.1 [85.5, 97.4] |
| NimbusMonoPS-Bold.otf | 100 | 11.0 [4.0, 19.0] | 88.0 [80.0, 95.0] |

## Speed

- Latency per sample: p50 1.981 s, p95 4.859 s
- Throughput: 1.71 samples/s
- Errors: 0
