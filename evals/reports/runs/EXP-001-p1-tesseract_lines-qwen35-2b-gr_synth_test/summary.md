# Run `EXP-001-p1-tesseract_lines-qwen35-2b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:35:16+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 10.2 [7.0, 13.5] |
| Valid structured output | 98.2 [96.8, 99.5] |
| Invented a value for a field not on the receipt | 88.9 [81.9, 95.8] |
| Wrong values that appear nowhere on the receipt | 61.1 [57.9, 64.2] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 32.8 [26.2, 39.5] | 47.6 [41.8, 53.6] | 400 |
| `merchant_vat_id` | 45.8 [40.0, 51.2] | 45.8 [40.0, 51.2] | 400 |
| `issue_date` | 69.8 [63.7, 75.0] | 69.8 [63.7, 75.0] | 400 |
| `issue_time` | 86.0 [83.2, 89.0] | 86.0 [83.2, 89.0] | 364 |
| `items` | 8.0 [4.5, 11.8] | 40.8 [36.7, 44.8] | 400 |
| `vat_breakdown` | 41.0 [35.5, 46.2] | 48.9 [44.2, 53.6] | 400 |
| `net_total` | 13.0 [8.8, 17.5] | 13.0 [8.8, 17.5] | 400 |
| `vat_total` | 41.0 [34.2, 47.5] | 41.0 [34.2, 47.5] | 400 |
| `total` | 45.2 [39.0, 51.0] | 45.2 [39.0, 51.0] | 400 |
| `payment_method` | 86.8 [82.8, 90.5] | 86.8 [82.8, 90.5] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.877 [0.861, 0.891] |
| The same, on values actually returned (missing fields excluded) | 0.869 [0.853, 0.885] |
| Receipts auto-approved (coverage) | 4.2 [2.2, 6.5] |
| Auto-approved receipts that are fully correct (precision) | 35.3 [10.0, 66.7] |
| Wrong receipts approved anyway | 3.1 [1.1, 5.2] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 23.1 | 6.5 | 5.6 |
| 0.6 | 23.1 | 6.5 | 5.6 |
| 0.7 | 35.3 | 4.2 | 3.1 |
| 0.75 | 35.3 | 4.2 | 3.1 |
| 0.8 | 35.3 | 4.2 | 3.1 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 9.0 [4.0, 15.0] | 47.0 [37.0, 57.0] |
| 1 | 100 | 21.0 [13.0, 29.0] | 62.0 [52.0, 72.0] |
| 2 | 100 | 11.0 [5.0, 18.0] | 51.0 [41.0, 61.0] |
| 3 | 100 | 0.0 [0.0, 0.0] | 21.0 [13.0, 29.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 9.4 [4.7, 14.8] | 37.5 [28.1, 46.9] |
| columns | 120 | 7.5 [2.5, 12.5] | 45.0 [35.0, 54.2] |
| twoline | 152 | 13.2 [7.2, 19.7] | 52.0 [42.1, 61.2] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 11.1 [6.1, 16.7] | 49.4 [40.6, 58.9] |
| 42 | 220 | 9.5 [5.5, 14.1] | 41.8 [34.5, 48.6] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 12.1 [6.0, 19.0] | 35.3 [25.9, 44.8] |
| DejaVuSansMono.ttf | 108 | 21.3 [13.9, 28.7] | 51.9 [42.6, 60.2] |
| FreeMonoBold.ttf | 76 | 0.0 [0.0, 0.0] | 43.4 [28.9, 57.9] |
| NimbusMonoPS-Bold.otf | 100 | 4.0 [1.0, 8.0] | 51.0 [39.0, 63.0] |

## Speed

- Latency per sample: p50 1.906 s, p95 4.898 s
- Throughput: 1.75 samples/s
- Errors: 7
