# Run `EXP-001b-p1-2b-v2-salvage-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:51:57+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 20.0 [9.0, 32.0] |
| Valid structured output | 99.0 [97.0, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 43.1 [37.8, 48.2] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 49.0 [34.0, 64.0] | 69.5 [60.0, 78.4] | 100 |
| `merchant_vat_id` | 74.0 [67.0, 81.0] | 74.0 [67.0, 81.0] | 100 |
| `issue_date` | 52.0 [35.0, 69.0] | 52.0 [35.0, 69.0] | 100 |
| `issue_time` | 77.0 [62.0, 90.0] | 77.0 [62.0, 90.0] | 100 |
| `items` | 7.0 [2.0, 14.0] | 51.8 [42.7, 60.1] | 100 |
| `vat_breakdown` | 47.0 [36.0, 58.0] | 52.2 [41.7, 62.3] | 100 |
| `net_total` | 3.0 [0.0, 8.0] | 3.0 [0.0, 8.0] | 100 |
| `vat_total` | 24.0 [10.0, 40.0] | 24.0 [10.0, 40.0] | 100 |
| `total` | 92.0 [87.0, 96.0] | 92.0 [87.0, 96.0] | 100 |
| `payment_method` | 97.0 [93.0, 100.0] | 97.0 [93.0, 100.0] | 100 |
| `mydata_mark` | 55.4 [41.3, 69.6] | 55.4 [41.3, 69.6] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.746 [0.695, 0.796] |
| The same, on values actually returned (missing fields excluded) | 0.737 [0.684, 0.788] |
| Receipts auto-approved (coverage) | 4.0 [0.0, 10.0] |
| Auto-approved receipts that are fully correct (precision) | 100.0 [100.0, 100.0] |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 28.6 | 14.0 | 12.5 |
| 0.6 | 28.6 | 14.0 | 12.5 |
| 0.7 | 100.0 | 4.0 | 0.0 |
| 0.75 | 100.0 | 4.0 | 0.0 |
| 0.8 | 100.0 | 4.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 16.0 [4.0, 32.0] | 100.0 [100.0, 100.0] |
| 1 | 25 | 36.0 [20.0, 56.0] | 100.0 [100.0, 100.0] |
| 2 | 25 | 20.0 [4.0, 36.0] | 88.0 [76.0, 100.0] |
| 3 | 25 | 8.0 [0.0, 20.0] | 80.0 [64.0, 96.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 41.7 [19.4, 66.7] | 91.7 [83.3, 100.0] |
| columns | 44 | 2.3 [0.0, 6.8] | 90.9 [84.1, 97.7] |
| twoline | 20 | 20.0 [0.0, 40.0] | 95.0 [85.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 19.4 [8.3, 31.9] | 91.7 [86.1, 97.2] |
| 42 | 28 | 21.4 [0.0, 50.0] | 92.9 [85.7, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 18.8 [0.0, 56.2] | 93.8 [81.2, 100.0] |
| DejaVuSansMono.ttf | 36 | 30.6 [8.3, 52.8] | 94.4 [86.1, 100.0] |
| FreeMonoBold.ttf | 28 | 21.4 [7.1, 35.7] | 89.3 [78.6, 96.4] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 90.0 [80.0, 100.0] |

## Speed

- Latency per sample: p50 2.384 s, p95 4.187 s
- Throughput: 1.58 samples/s
- Errors: 1
