# Run `EXP-001b-p1-2b-v1-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T21:16:30+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 6.0 [1.0, 14.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 59.9 [53.8, 66.4] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 48.0 [34.0, 63.0] | 68.9 [59.1, 77.9] | 100 |
| `merchant_vat_id` | 71.0 [64.0, 78.0] | 71.0 [64.0, 78.0] | 100 |
| `issue_date` | 64.0 [48.0, 80.0] | 64.0 [48.0, 80.0] | 100 |
| `issue_time` | 78.0 [64.0, 90.0] | 78.0 [64.0, 90.0] | 100 |
| `items` | 8.0 [2.0, 15.0] | 51.1 [42.1, 59.7] | 100 |
| `vat_breakdown` | 63.0 [55.0, 71.0] | 63.8 [55.0, 72.2] | 100 |
| `net_total` | 10.0 [2.0, 19.0] | 10.0 [2.0, 19.0] | 100 |
| `vat_total` | 60.0 [47.0, 73.0] | 60.0 [47.0, 73.0] | 100 |
| `total` | 37.0 [22.0, 52.0] | 37.0 [22.0, 52.0] | 100 |
| `payment_method` | 88.0 [80.0, 95.0] | 88.0 [80.0, 95.0] | 100 |
| `mydata_mark` | 87.0 [80.4, 92.4] | 87.0 [80.4, 92.4] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.906 [0.866, 0.940] |
| The same, on values actually returned (missing fields excluded) | 0.906 [0.866, 0.940] |
| Receipts auto-approved (coverage) | 6.0 [1.0, 13.0] |
| Auto-approved receipts that are fully correct (precision) | 16.7 [0.0, 100.0] |
| Wrong receipts approved anyway | 5.3 [0.0, 13.3] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 10.0 | 10.0 | 9.6 |
| 0.6 | 10.0 | 10.0 | 9.6 |
| 0.7 | 16.7 | 6.0 | 5.3 |
| 0.75 | 16.7 | 6.0 | 5.3 |
| 0.8 | 16.7 | 6.0 | 5.3 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 4.0 [0.0, 12.0] | 40.0 [20.0, 60.0] |
| 1 | 25 | 8.0 [0.0, 20.0] | 44.0 [24.0, 64.0] |
| 2 | 25 | 8.0 [0.0, 20.0] | 44.0 [24.0, 64.0] |
| 3 | 25 | 4.0 [0.0, 12.0] | 20.0 [4.0, 36.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 11.1 [0.0, 27.8] | 33.3 [8.3, 58.3] |
| columns | 44 | 2.3 [0.0, 6.8] | 40.9 [18.2, 63.6] |
| twoline | 20 | 5.0 [0.0, 15.0] | 35.0 [5.0, 70.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 6.9 [0.0, 16.7] | 38.9 [20.8, 58.3] |
| 42 | 28 | 3.6 [0.0, 10.7] | 32.1 [7.1, 57.1] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 0.0 [0.0, 0.0] | 18.8 [0.0, 56.2] |
| DejaVuSansMono.ttf | 36 | 13.9 [2.8, 33.3] | 38.9 [16.7, 63.9] |
| FreeMonoBold.ttf | 28 | 3.6 [0.0, 10.7] | 28.6 [3.6, 57.1] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 60.0 [30.0, 85.0] |

## Speed

- Latency per sample: p50 2.273 s, p95 4.575 s
- Throughput: 1.57 samples/s
- Errors: 0
