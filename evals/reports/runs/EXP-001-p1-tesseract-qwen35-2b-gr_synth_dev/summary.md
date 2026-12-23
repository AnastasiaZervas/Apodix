# Run `EXP-001-p1-tesseract-qwen35-2b-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:21:22+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 6.0 [2.0, 11.0] |
| Valid structured output | 89.0 [83.0, 94.0] |
| Invented a value for a field not on the receipt | 75.0 [75.0, 75.0] |
| Wrong values that appear nowhere on the receipt | 57.3 [51.0, 63.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 37.0 [24.0, 49.0] | 46.8 [33.8, 58.9] | 100 |
| `merchant_vat_id` | 46.0 [35.0, 56.0] | 46.0 [35.0, 56.0] | 100 |
| `issue_date` | 55.0 [46.0, 63.0] | 55.0 [46.0, 63.0] | 100 |
| `issue_time` | 66.0 [61.0, 71.0] | 66.0 [61.0, 71.0] | 100 |
| `items` | 5.0 [0.0, 11.0] | 30.3 [24.2, 35.9] | 100 |
| `vat_breakdown` | 36.0 [28.0, 44.0] | 39.6 [33.3, 45.8] | 100 |
| `net_total` | 9.0 [2.0, 17.0] | 9.0 [2.0, 17.0] | 100 |
| `vat_total` | 31.0 [22.0, 40.0] | 31.0 [22.0, 40.0] | 100 |
| `total` | 26.0 [17.0, 35.0] | 26.0 [17.0, 35.0] | 100 |
| `payment_method` | 50.0 [43.0, 57.0] | 50.0 [43.0, 57.0] | 100 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.928 [0.907, 0.948] |
| The same, on values actually returned (missing fields excluded) | 0.893 [0.868, 0.919] |
| Receipts auto-approved (coverage) | 3.0 [0.0, 8.0] |
| Auto-approved receipts that are fully correct (precision) | 33.3 [0.0, 100.0] |
| Wrong receipts approved anyway | 2.1 [0.0, 6.5] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 14.3 | 7.0 | 6.4 |
| 0.6 | 14.3 | 7.0 | 6.4 |
| 0.7 | 33.3 | 3.0 | 2.1 |
| 0.75 | 33.3 | 3.0 | 2.1 |
| 0.8 | 33.3 | 3.0 | 2.1 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 16.0 [4.0, 32.0] | 56.0 [36.0, 76.0] |
| 1 | 25 | 8.0 [0.0, 20.0] | 32.0 [16.0, 52.0] |
| 2 | 25 | 0.0 [0.0, 0.0] | 16.0 [4.0, 32.0] |
| 3 | 25 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 11.1 [0.0, 22.2] | 27.8 [13.9, 44.4] |
| columns | 44 | 2.3 [0.0, 6.8] | 22.7 [13.6, 31.8] |
| twoline | 20 | 5.0 [0.0, 15.0] | 30.0 [5.0, 55.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 8.3 [2.8, 15.3] | 27.8 [18.1, 38.9] |
| 42 | 28 | 0.0 [0.0, 0.0] | 21.4 [7.1, 35.7] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 6.2 [0.0, 18.8] | 12.5 [0.0, 25.0] |
| DejaVuSansMono.ttf | 36 | 13.9 [2.8, 25.0] | 25.0 [11.1, 41.7] |
| FreeMonoBold.ttf | 28 | 0.0 [0.0, 0.0] | 28.6 [14.3, 42.9] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 35.0 [15.0, 60.0] |

## Speed

- Latency per sample: p50 1.609 s, p95 4.005 s
- Throughput: 2.10 samples/s
- Errors: 11
