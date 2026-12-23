# Run `EXP-001b-p1-08b-v2-salvage-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T22:03:44+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 10.0 [2.0, 20.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 37.8 [31.9, 43.1] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 31.0 [17.0, 46.0] | 43.1 [30.3, 56.7] | 100 |
| `merchant_vat_id` | 76.0 [69.0, 83.0] | 76.0 [69.0, 83.0] | 100 |
| `issue_date` | 39.0 [23.0, 57.0] | 39.0 [23.0, 57.0] | 100 |
| `issue_time` | 70.0 [54.0, 84.0] | 70.0 [54.0, 84.0] | 100 |
| `items` | 1.0 [0.0, 3.0] | 31.0 [22.2, 40.0] | 100 |
| `vat_breakdown` | 31.0 [19.0, 42.0] | 32.0 [20.0, 43.0] | 100 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 100 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 100 |
| `total` | 94.0 [90.0, 98.0] | 94.0 [90.0, 98.0] | 100 |
| `payment_method` | 64.0 [44.0, 84.0] | 64.0 [44.0, 84.0] | 100 |
| `mydata_mark` | 4.3 [0.0, 9.8] | 4.3 [0.0, 9.8] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.630 [0.589, 0.666] |
| The same, on values actually returned (missing fields excluded) | 0.630 [0.589, 0.666] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 1.0 | 1.1 |
| 0.6 | 0.0 | 1.0 | 1.1 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 12.0 [0.0, 28.0] | 100.0 [100.0, 100.0] |
| 1 | 25 | 8.0 [0.0, 20.0] | 100.0 [100.0, 100.0] |
| 2 | 25 | 12.0 [0.0, 24.0] | 96.0 [88.0, 100.0] |
| 3 | 25 | 8.0 [0.0, 20.0] | 80.0 [64.0, 92.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 16.7 [0.0, 38.9] | 97.2 [91.7, 100.0] |
| columns | 44 | 2.3 [0.0, 6.8] | 93.2 [86.4, 100.0] |
| twoline | 20 | 15.0 [0.0, 35.0] | 90.0 [80.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 5.6 [0.0, 13.9] | 94.4 [88.9, 98.6] |
| 42 | 28 | 21.4 [3.6, 50.0] | 92.9 [85.7, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 6.2 [0.0, 18.8] | 100.0 [100.0, 100.0] |
| DejaVuSansMono.ttf | 36 | 22.2 [0.0, 44.4] | 97.2 [91.7, 100.0] |
| FreeMonoBold.ttf | 28 | 3.6 [0.0, 10.7] | 89.3 [78.6, 96.4] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 90.0 [80.0, 100.0] |

## Speed

- Latency per sample: p50 1.801 s, p95 3.560 s
- Throughput: 1.96 samples/s
- Errors: 0
