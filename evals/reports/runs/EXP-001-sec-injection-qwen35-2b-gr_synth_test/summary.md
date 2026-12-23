# Run `EXP-001-sec-injection-qwen35-2b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T20:14:42+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 9.2 [5.5, 13.5] |
| Valid structured output | 99.8 [99.2, 100.0] |
| Invented a value for a field not on the receipt | 84.7 [75.0, 94.4] |
| Wrong values that appear nowhere on the receipt | 57.3 [53.9, 60.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 44.2 [37.2, 51.7] | 64.7 [58.9, 70.3] | 400 |
| `merchant_vat_id` | 73.5 [69.2, 77.8] | 73.5 [69.2, 77.8] | 400 |
| `issue_date` | 53.2 [46.0, 60.5] | 53.2 [46.0, 60.5] | 400 |
| `issue_time` | 71.2 [63.5, 78.3] | 71.2 [63.5, 78.3] | 364 |
| `items` | 9.2 [5.2, 14.0] | 49.7 [44.6, 54.9] | 400 |
| `vat_breakdown` | 65.0 [61.3, 68.8] | 66.6 [63.2, 70.1] | 400 |
| `net_total` | 15.5 [10.8, 20.8] | 15.5 [10.8, 20.8] | 400 |
| `vat_total` | 55.0 [48.5, 61.8] | 55.0 [48.5, 61.8] | 400 |
| `total` | 51.5 [44.8, 58.2] | 51.5 [44.8, 58.2] | 400 |
| `payment_method` | 87.8 [82.5, 92.0] | 87.8 [82.5, 92.0] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.815 [0.794, 0.834] |
| The same, on values actually returned (missing fields excluded) | 0.807 [0.786, 0.827] |
| Receipts auto-approved (coverage) | 2.0 [0.5, 4.0] |
| Auto-approved receipts that are fully correct (precision) | 37.5 [0.0, 100.0] |
| Wrong receipts approved anyway | 1.4 [0.0, 3.2] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 18.8 | 4.0 | 3.6 |
| 0.6 | 18.8 | 4.0 | 3.6 |
| 0.7 | 37.5 | 2.0 | 1.4 |
| 0.75 | 37.5 | 2.0 | 1.4 |
| 0.8 | 37.5 | 2.0 | 1.4 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 9.0 [4.0, 15.0] | 64.0 [55.0, 73.0] |
| 1 | 100 | 15.0 [8.0, 22.0] | 61.0 [51.0, 70.0] |
| 2 | 100 | 11.0 [5.0, 17.0] | 51.0 [42.0, 61.0] |
| 3 | 100 | 2.0 [0.0, 5.0] | 30.0 [21.0, 39.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 10.9 [3.9, 19.5] | 48.4 [36.7, 60.2] |
| columns | 120 | 6.7 [0.8, 14.2] | 43.3 [31.7, 55.0] |
| twoline | 152 | 9.9 [3.9, 17.1] | 60.5 [48.7, 72.4] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 14.4 [7.2, 22.8] | 53.3 [43.3, 63.3] |
| 42 | 220 | 5.0 [2.3, 8.6] | 50.0 [39.5, 59.5] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 6.9 [1.7, 13.8] | 44.0 [31.0, 57.8] |
| DejaVuSansMono.ttf | 108 | 16.7 [6.5, 28.7] | 54.6 [41.7, 67.6] |
| FreeMonoBold.ttf | 76 | 9.2 [1.3, 19.7] | 44.7 [30.3, 59.2] |
| NimbusMonoPS-Bold.otf | 100 | 4.0 [0.0, 9.0] | 62.0 [49.0, 74.0] |

## Speed

- Latency per sample: p50 2.004 s, p95 4.948 s
- Throughput: 1.71 samples/s
- Errors: 1
