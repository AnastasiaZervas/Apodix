# Run `EXP-001b-p1-2b-v2-salvage-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T22:01:21+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 10.0 [0.0, 25.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 43.1 [33.3, 53.8] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 30.0 [10.0, 52.5] | 53.0 [30.2, 73.3] | 40 |
| `merchant_vat_id` | 80.0 [70.0, 90.0] | 80.0 [70.0, 90.0] | 40 |
| `issue_date` | 40.0 [15.0, 67.5] | 40.0 [15.0, 67.5] | 40 |
| `issue_time` | 67.5 [42.5, 87.5] | 67.5 [42.5, 87.5] | 40 |
| `items` | 2.5 [0.0, 7.5] | 57.0 [48.1, 64.5] | 40 |
| `vat_breakdown` | 62.5 [52.5, 72.5] | 66.8 [59.7, 73.0] | 40 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `vat_total` | 32.5 [10.0, 60.0] | 32.5 [10.0, 60.0] | 40 |
| `total` | 92.5 [80.0, 100.0] | 92.5 [80.0, 100.0] | 40 |
| `payment_method` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 40 |
| `mydata_mark` | 45.0 [22.5, 67.5] | 45.0 [22.5, 67.5] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.684 [0.609, 0.774] |
| The same, on values actually returned (missing fields excluded) | 0.684 [0.609, 0.774] |
| Receipts auto-approved (coverage) | 7.5 [0.0, 20.0] |
| Auto-approved receipts that are fully correct (precision) | 33.3 [0.0, 100.0] |
| Wrong receipts approved anyway | 5.6 [0.0, 17.6] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 16.7 | 15.0 | 13.9 |
| 0.6 | 16.7 | 15.0 | 13.9 |
| 0.7 | 33.3 | 7.5 | 5.6 |
| 0.75 | 33.3 | 7.5 | 5.6 |
| 0.8 | 33.3 | 7.5 | 5.6 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 10.0 [0.0, 30.0] | 100.0 [100.0, 100.0] |
| 1 | 10 | 20.0 [0.0, 50.0] | 100.0 [100.0, 100.0] |
| 2 | 10 | 10.0 [0.0, 30.0] | 90.0 [70.0, 100.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 80.0 [50.0, 100.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 16.7 [0.0, 50.0] | 100.0 [100.0, 100.0] |
| columns | 20 | 0.0 [0.0, 0.0] | 85.0 [65.0, 100.0] |
| twoline | 8 | 25.0 [0.0, 50.0] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| 42 | 36 | 11.1 [0.0, 27.8] | 91.7 [77.8, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 12.5 [0.0, 37.5] | 93.8 [81.2, 100.0] |
| DejaVuSansMono.ttf | 8 | 25.0 [0.0, 50.0] | 100.0 [100.0, 100.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 75.0 [50.0, 100.0] |

## Speed

- Latency per sample: p50 2.000 s, p95 4.228 s
- Throughput: 0.43 samples/s
- Errors: 0
