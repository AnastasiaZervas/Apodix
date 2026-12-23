# Run `EXP-001-p1-greek_ocr-qwen35-08b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:03:13+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 12.2 [7.8, 17.0] |
| Valid structured output | 99.8 [99.2, 100.0] |
| Invented a value for a field not on the receipt | 72.2 [52.8, 88.9] |
| Wrong values that appear nowhere on the receipt | 42.4 [39.3, 45.6] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 40.5 [33.0, 48.5] | 50.0 [42.4, 57.3] | 400 |
| `merchant_vat_id` | 90.2 [87.0, 93.2] | 90.2 [87.0, 93.2] | 400 |
| `issue_date` | 44.0 [36.0, 52.0] | 44.0 [36.0, 52.0] | 400 |
| `issue_time` | 67.9 [59.6, 75.0] | 67.9 [59.6, 75.0] | 364 |
| `items` | 5.8 [2.5, 9.5] | 35.1 [29.9, 40.0] | 400 |
| `vat_breakdown` | 19.2 [14.0, 24.5] | 21.5 [16.4, 27.1] | 400 |
| `net_total` | 0.2 [0.0, 0.8] | 0.2 [0.0, 0.8] | 400 |
| `vat_total` | 7.2 [4.5, 10.0] | 7.2 [4.5, 10.0] | 400 |
| `total` | 74.2 [68.8, 79.5] | 74.2 [68.8, 79.5] | 400 |
| `payment_method` | 77.5 [69.2, 85.0] | 77.5 [69.2, 85.0] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.747 [0.724, 0.770] |
| The same, on values actually returned (missing fields excluded) | 0.744 [0.721, 0.767] |
| Receipts auto-approved (coverage) | 0.5 [0.0, 1.5] |
| Auto-approved receipts that are fully correct (precision) | 50.0 [50.0, 50.0] |
| Wrong receipts approved anyway | 0.3 [0.0, 0.9] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 50.0 | 0.5 | 0.3 |
| 0.6 | 50.0 | 0.5 | 0.3 |
| 0.7 | 50.0 | 0.5 | 0.3 |
| 0.75 | 50.0 | 0.5 | 0.3 |
| 0.8 | 50.0 | 0.5 | 0.3 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 14.0 [8.0, 21.0] | 68.0 [59.0, 77.0] |
| 1 | 100 | 20.0 [13.0, 28.0] | 82.0 [74.0, 90.0] |
| 2 | 100 | 12.0 [6.0, 19.0] | 83.0 [75.0, 90.0] |
| 3 | 100 | 3.0 [0.0, 7.0] | 64.0 [55.0, 73.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 10.9 [3.9, 19.5] | 70.3 [60.2, 79.7] |
| columns | 120 | 15.0 [5.8, 25.0] | 70.0 [59.2, 80.8] |
| twoline | 152 | 11.2 [4.6, 19.1] | 80.9 [72.4, 88.2] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 13.3 [6.1, 21.7] | 79.4 [71.7, 86.1] |
| 42 | 220 | 11.4 [5.9, 17.3] | 70.0 [62.3, 77.7] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 14.7 [5.2, 25.0] | 64.7 [55.2, 73.3] |
| DejaVuSansMono.ttf | 108 | 9.3 [1.9, 18.5] | 74.1 [60.2, 86.1] |
| FreeMonoBold.ttf | 76 | 10.5 [1.3, 22.4] | 76.3 [64.5, 86.8] |
| NimbusMonoPS-Bold.otf | 100 | 14.0 [6.0, 23.0] | 84.0 [75.0, 92.0] |

## Speed

- Latency per sample: p50 1.675 s, p95 4.365 s
- Throughput: 1.92 samples/s
- Errors: 1
