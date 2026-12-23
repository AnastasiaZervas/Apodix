# Run `EXP-001b-p1-2b-v2-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:44:08+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 19.0 [13.2, 24.8] |
| Valid structured output | 99.8 [99.2, 100.0] |
| Invented a value for a field not on the receipt | 98.6 [95.8, 100.0] |
| Wrong values that appear nowhere on the receipt | 44.1 [41.0, 47.0] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 47.8 [40.8, 55.0] | 71.5 [66.0, 76.8] | 400 |
| `merchant_vat_id` | 78.2 [74.8, 82.0] | 78.2 [74.8, 82.0] | 400 |
| `issue_date` | 45.5 [38.0, 53.0] | 45.5 [38.0, 53.0] | 400 |
| `issue_time` | 74.2 [66.5, 81.0] | 74.2 [66.5, 81.0] | 364 |
| `items` | 10.8 [6.2, 15.8] | 51.7 [46.7, 56.7] | 400 |
| `vat_breakdown` | 56.2 [51.0, 61.3] | 58.5 [53.5, 63.2] | 400 |
| `net_total` | 2.5 [0.5, 5.0] | 2.5 [0.5, 5.0] | 400 |
| `vat_total` | 32.2 [25.0, 39.8] | 32.2 [25.0, 39.8] | 400 |
| `total` | 93.0 [89.8, 95.8] | 93.0 [89.8, 95.8] | 400 |
| `payment_method` | 97.8 [95.8, 99.2] | 97.8 [95.8, 99.2] | 400 |
| `mydata_mark` | 52.7 [45.9, 59.6] | 52.7 [45.9, 59.6] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.698 [0.675, 0.721] |
| The same, on values actually returned (missing fields excluded) | 0.695 [0.672, 0.717] |
| Receipts auto-approved (coverage) | 5.0 [2.5, 7.8] |
| Auto-approved receipts that are fully correct (precision) | 60.0 [31.2, 86.7] |
| Wrong receipts approved anyway | 2.5 [0.6, 4.7] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 24.0 | 12.5 | 11.7 |
| 0.6 | 24.0 | 12.5 | 11.7 |
| 0.7 | 60.0 | 5.0 | 2.5 |
| 0.75 | 60.0 | 5.0 | 2.5 |
| 0.8 | 60.0 | 5.0 | 2.5 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 20.0 [12.0, 28.0] | 99.0 [97.0, 100.0] |
| 1 | 100 | 27.0 [18.0, 36.0] | 99.0 [97.0, 100.0] |
| 2 | 100 | 23.0 [15.0, 32.0] | 96.0 [92.0, 99.0] |
| 3 | 100 | 6.0 [2.0, 11.0] | 78.0 [70.0, 85.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 28.9 [18.8, 40.6] | 94.5 [90.6, 97.7] |
| columns | 120 | 11.7 [4.2, 20.8] | 89.2 [80.8, 95.8] |
| twoline | 152 | 16.4 [7.9, 25.7] | 94.7 [90.8, 98.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 21.7 [12.8, 31.7] | 96.1 [93.3, 98.3] |
| 42 | 220 | 16.8 [10.5, 23.6] | 90.5 [85.5, 94.5] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 16.4 [7.8, 25.9] | 94.8 [90.5, 98.3] |
| DejaVuSansMono.ttf | 108 | 35.2 [22.2, 49.1] | 96.3 [91.7, 100.0] |
| FreeMonoBold.ttf | 76 | 10.5 [2.6, 21.1] | 90.8 [85.5, 96.1] |
| NimbusMonoPS-Bold.otf | 100 | 11.0 [3.0, 20.0] | 89.0 [80.0, 97.0] |

## Speed

- Latency per sample: p50 2.039 s, p95 4.917 s
- Throughput: 1.68 samples/s
- Errors: 1
