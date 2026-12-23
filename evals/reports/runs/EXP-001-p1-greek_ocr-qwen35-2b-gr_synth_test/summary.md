# Run `EXP-001-p1-greek_ocr-qwen35-2b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:46:44+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 19.0 [13.2, 24.8] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 88.9 [76.4, 98.6] |
| Wrong values that appear nowhere on the receipt | 54.4 [51.3, 57.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 66.8 [60.2, 73.0] | 80.2 [75.6, 84.3] | 400 |
| `merchant_vat_id` | 85.2 [81.5, 88.5] | 85.2 [81.5, 88.5] | 400 |
| `issue_date` | 53.5 [45.2, 61.5] | 53.5 [45.2, 61.5] | 400 |
| `issue_time` | 71.7 [63.5, 79.1] | 71.7 [63.5, 79.1] | 364 |
| `items` | 18.0 [12.5, 24.2] | 57.2 [51.5, 62.4] | 400 |
| `vat_breakdown` | 70.5 [66.8, 74.5] | 74.4 [71.0, 77.9] | 400 |
| `net_total` | 19.5 [13.8, 25.8] | 19.5 [13.8, 25.8] | 400 |
| `vat_total` | 57.5 [50.2, 64.5] | 57.5 [50.2, 64.5] | 400 |
| `total` | 49.2 [42.0, 56.5] | 49.2 [42.0, 56.5] | 400 |
| `payment_method` | 90.5 [86.2, 94.2] | 90.5 [86.2, 94.2] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.910 [0.892, 0.926] |
| The same, on values actually returned (missing fields excluded) | 0.904 [0.885, 0.921] |
| Receipts auto-approved (coverage) | 12.0 [7.2, 17.0] |
| Auto-approved receipts that are fully correct (precision) | 77.1 [58.3, 93.3] |
| Wrong receipts approved anyway | 3.4 [0.9, 6.4] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 57.4 | 17.0 | 9.0 |
| 0.6 | 57.4 | 17.0 | 9.0 |
| 0.7 | 77.1 | 12.0 | 3.4 |
| 0.75 | 77.1 | 12.0 | 3.4 |
| 0.8 | 77.1 | 12.0 | 3.4 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 27.0 [18.0, 36.0] | 51.0 [41.0, 61.0] |
| 1 | 100 | 25.0 [17.0, 34.0] | 52.0 [42.0, 61.0] |
| 2 | 100 | 21.0 [13.0, 29.0] | 57.0 [48.0, 66.0] |
| 3 | 100 | 3.0 [0.0, 7.0] | 37.0 [28.0, 46.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 15.6 [7.8, 24.2] | 41.4 [28.9, 54.7] |
| columns | 120 | 11.7 [5.8, 18.3] | 40.8 [30.0, 51.7] |
| twoline | 152 | 27.6 [16.4, 38.8] | 62.5 [50.7, 74.3] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 24.4 [15.6, 33.9] | 51.1 [41.1, 62.2] |
| 42 | 220 | 14.5 [7.7, 21.8] | 47.7 [37.3, 57.7] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 15.5 [6.9, 25.9] | 39.7 [27.6, 51.7] |
| DejaVuSansMono.ttf | 108 | 19.4 [8.3, 33.3] | 48.1 [32.4, 63.9] |
| FreeMonoBold.ttf | 76 | 27.6 [14.5, 40.8] | 50.0 [31.6, 67.1] |
| NimbusMonoPS-Bold.otf | 100 | 16.0 [7.0, 27.0] | 61.0 [48.0, 73.0] |

## Speed

- Latency per sample: p50 2.008 s, p95 4.731 s
- Throughput: 1.75 samples/s
- Errors: 0
