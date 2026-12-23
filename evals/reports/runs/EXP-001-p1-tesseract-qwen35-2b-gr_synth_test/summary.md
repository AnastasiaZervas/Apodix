# Run `EXP-001-p1-tesseract-qwen35-2b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:24:26+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 11.5 [8.0, 15.2] |
| Valid structured output | 93.2 [91.0, 95.5] |
| Invented a value for a field not on the receipt | 63.9 [51.4, 77.8] |
| Wrong values that appear nowhere on the receipt | 57.3 [53.6, 61.1] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 37.5 [31.5, 43.8] | 50.0 [44.2, 55.4] | 400 |
| `merchant_vat_id` | 48.5 [43.8, 53.2] | 48.5 [43.8, 53.2] | 400 |
| `issue_date` | 57.0 [52.5, 61.3] | 57.0 [52.5, 61.3] | 400 |
| `issue_time` | 65.7 [63.2, 68.4] | 65.7 [63.2, 68.4] | 364 |
| `items` | 5.2 [3.0, 7.8] | 31.4 [27.6, 34.8] | 400 |
| `vat_breakdown` | 34.2 [30.8, 37.8] | 38.1 [35.1, 41.1] | 400 |
| `net_total` | 11.8 [8.2, 15.5] | 11.8 [8.2, 15.5] | 400 |
| `vat_total` | 29.2 [24.5, 34.0] | 29.2 [24.5, 34.0] | 400 |
| `total` | 33.8 [28.5, 38.8] | 33.8 [28.5, 38.8] | 400 |
| `payment_method` | 63.5 [58.8, 68.0] | 63.5 [58.8, 68.0] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.926 [0.915, 0.936] |
| The same, on values actually returned (missing fields excluded) | 0.891 [0.876, 0.904] |
| Receipts auto-approved (coverage) | 6.2 [3.5, 9.2] |
| Auto-approved receipts that are fully correct (precision) | 52.0 [28.6, 75.0] |
| Wrong receipts approved anyway | 3.4 [1.4, 5.9] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 37.1 | 8.8 | 6.2 |
| 0.6 | 37.1 | 8.8 | 6.2 |
| 0.7 | 52.0 | 6.2 | 3.4 |
| 0.75 | 52.0 | 6.2 | 3.4 |
| 0.8 | 52.0 | 6.2 | 3.4 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 18.0 [11.0, 26.0] | 53.0 [44.0, 63.0] |
| 1 | 100 | 27.0 [18.0, 36.0] | 59.0 [49.0, 69.0] |
| 2 | 100 | 1.0 [0.0, 3.0] | 20.0 [12.0, 28.0] |
| 3 | 100 | 0.0 [0.0, 0.0] | 3.0 [0.0, 7.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 10.2 [4.7, 16.4] | 31.2 [21.9, 40.6] |
| columns | 120 | 9.2 [3.3, 15.8] | 29.2 [20.8, 37.5] |
| twoline | 152 | 14.5 [8.6, 21.1] | 39.5 [31.6, 47.4] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 10.6 [6.1, 15.6] | 35.6 [27.8, 43.3] |
| 42 | 220 | 12.3 [7.3, 17.3] | 32.3 [25.5, 38.6] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 13.8 [6.9, 20.7] | 25.0 [16.4, 33.6] |
| DejaVuSansMono.ttf | 108 | 22.2 [13.9, 31.5] | 38.9 [28.7, 48.1] |
| FreeMonoBold.ttf | 76 | 1.3 [0.0, 3.9] | 30.3 [18.4, 42.1] |
| NimbusMonoPS-Bold.otf | 100 | 5.0 [1.0, 9.0] | 41.0 [31.0, 50.0] |

## Speed

- Latency per sample: p50 1.604 s, p95 4.292 s
- Throughput: 2.21 samples/s
- Errors: 27
