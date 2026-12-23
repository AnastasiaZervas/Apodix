# Run `EXP-001b-p1-2b-v1-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:20:29+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 11.2 [7.0, 16.0] |
| Valid structured output | 99.5 [98.8, 100.0] |
| Invented a value for a field not on the receipt | 94.4 [84.7, 100.0] |
| Wrong values that appear nowhere on the receipt | 56.8 [53.1, 60.4] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 45.8 [38.8, 53.2] | 69.1 [63.4, 74.6] | 400 |
| `merchant_vat_id` | 76.2 [72.2, 80.0] | 76.2 [72.2, 80.0] | 400 |
| `issue_date` | 54.0 [46.2, 61.5] | 54.0 [46.2, 61.5] | 400 |
| `issue_time` | 73.1 [65.4, 79.9] | 73.1 [65.4, 79.9] | 364 |
| `items` | 9.8 [5.8, 14.5] | 50.3 [45.1, 55.3] | 400 |
| `vat_breakdown` | 66.2 [63.0, 69.5] | 67.9 [64.7, 70.9] | 400 |
| `net_total` | 17.8 [12.5, 23.5] | 17.8 [12.5, 23.5] | 400 |
| `vat_total` | 58.5 [51.7, 65.2] | 58.5 [51.7, 65.2] | 400 |
| `total` | 52.0 [45.0, 58.8] | 52.0 [45.0, 58.8] | 400 |
| `payment_method` | 90.0 [85.2, 93.8] | 90.0 [85.2, 93.8] | 400 |
| `mydata_mark` | 78.6 [73.9, 83.0] | 78.6 [73.9, 83.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.868 [0.849, 0.885] |
| The same, on values actually returned (missing fields excluded) | 0.865 [0.846, 0.882] |
| Receipts auto-approved (coverage) | 7.2 [3.8, 11.2] |
| Auto-approved receipts that are fully correct (precision) | 51.7 [25.0, 77.3] |
| Wrong receipts approved anyway | 3.9 [1.4, 6.9] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 27.3 | 13.8 | 11.3 |
| 0.6 | 27.3 | 13.8 | 11.3 |
| 0.7 | 51.7 | 7.2 | 3.9 |
| 0.75 | 51.7 | 7.2 | 3.9 |
| 0.8 | 51.7 | 7.2 | 3.9 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 13.0 [7.0, 20.0] | 66.0 [57.0, 75.0] |
| 1 | 100 | 18.0 [11.0, 26.0] | 62.0 [52.0, 71.0] |
| 2 | 100 | 11.0 [5.0, 17.0] | 49.0 [39.0, 58.0] |
| 3 | 100 | 3.0 [0.0, 7.0] | 31.0 [22.0, 40.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 11.7 [3.9, 21.1] | 45.3 [32.8, 57.8] |
| columns | 120 | 9.2 [2.5, 16.7] | 50.0 [38.3, 62.5] |
| twoline | 152 | 12.5 [5.3, 20.4] | 59.2 [47.4, 70.4] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 16.7 [8.9, 26.1] | 53.9 [43.9, 64.4] |
| 42 | 220 | 6.8 [3.2, 10.9] | 50.5 [39.5, 60.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 12.1 [4.3, 20.7] | 42.2 [28.4, 56.0] |
| DejaVuSansMono.ttf | 108 | 16.7 [7.4, 28.7] | 56.5 [42.6, 69.4] |
| FreeMonoBold.ttf | 76 | 10.5 [2.6, 21.1] | 52.6 [36.8, 68.4] |
| NimbusMonoPS-Bold.otf | 100 | 5.0 [0.0, 12.0] | 58.0 [45.0, 71.0] |

## Speed

- Latency per sample: p50 2.059 s, p95 4.940 s
- Throughput: 1.69 samples/s
- Errors: 2
