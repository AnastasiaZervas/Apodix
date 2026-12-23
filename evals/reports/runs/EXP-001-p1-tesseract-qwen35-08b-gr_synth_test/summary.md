# Run `EXP-001-p1-tesseract-qwen35-08b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:41:19+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 8.5 [5.5, 12.0] |
| Valid structured output | 92.8 [90.2, 95.0] |
| Invented a value for a field not on the receipt | 72.2 [56.9, 86.1] |
| Wrong values that appear nowhere on the receipt | 56.5 [53.1, 59.9] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 20.2 [15.0, 26.0] | 28.4 [22.9, 33.9] | 400 |
| `merchant_vat_id` | 59.2 [55.2, 63.0] | 59.2 [55.2, 63.0] | 400 |
| `issue_date` | 59.2 [55.2, 63.2] | 59.2 [55.2, 63.2] | 400 |
| `issue_time` | 65.4 [62.9, 68.1] | 65.4 [62.9, 68.1] | 364 |
| `items` | 1.8 [0.5, 3.5] | 20.3 [17.3, 23.2] | 400 |
| `vat_breakdown` | 8.8 [6.0, 11.8] | 10.5 [7.7, 13.6] | 400 |
| `net_total` | 1.5 [0.5, 2.8] | 1.5 [0.5, 2.8] | 400 |
| `vat_total` | 3.0 [1.2, 5.0] | 3.0 [1.2, 5.0] | 400 |
| `total` | 44.5 [40.5, 48.2] | 44.5 [40.5, 48.2] | 400 |
| `payment_method` | 63.5 [56.5, 70.0] | 63.5 [56.5, 70.0] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.848 [0.833, 0.862] |
| The same, on values actually returned (missing fields excluded) | 0.824 [0.807, 0.840] |
| Receipts auto-approved (coverage) | 0.2 [0.0, 0.8] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 0.3 [0.0, 0.8] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 0.5 | 0.5 |
| 0.6 | 0.0 | 0.5 | 0.5 |
| 0.7 | 0.0 | 0.2 | 0.3 |
| 0.75 | 0.0 | 0.2 | 0.3 |
| 0.8 | 0.0 | 0.2 | 0.3 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 13.0 [7.0, 20.0] | 76.0 [68.0, 84.0] |
| 1 | 100 | 20.0 [13.0, 28.0] | 77.0 [68.0, 85.0] |
| 2 | 100 | 1.0 [0.0, 3.0] | 23.0 [15.0, 31.0] |
| 3 | 100 | 0.0 [0.0, 0.0] | 2.0 [0.0, 5.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 9.4 [3.9, 15.6] | 46.1 [39.1, 52.3] |
| columns | 120 | 8.3 [2.5, 15.8] | 43.3 [35.8, 50.0] |
| twoline | 152 | 7.9 [3.3, 13.2] | 44.1 [37.5, 50.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 3.9 [0.6, 8.3] | 43.9 [37.8, 50.6] |
| 42 | 220 | 12.3 [7.3, 17.3] | 45.0 [40.5, 49.1] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 14.7 [6.9, 23.3] | 44.8 [36.2, 52.6] |
| DejaVuSansMono.ttf | 108 | 11.1 [4.6, 18.5] | 39.8 [32.4, 47.2] |
| FreeMonoBold.ttf | 76 | 0.0 [0.0, 0.0] | 46.1 [38.2, 52.6] |
| NimbusMonoPS-Bold.otf | 100 | 5.0 [1.0, 9.0] | 48.0 [42.0, 54.0] |

## Speed

- Latency per sample: p50 1.359 s, p95 3.893 s
- Throughput: 2.45 samples/s
- Errors: 29
