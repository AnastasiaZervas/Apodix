# Run `EXP-001-p1-ppocr_el-qwen35-08b-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:19:03+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 2.5 [0.0, 7.5] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 40.1 [33.1, 46.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 10.0 [0.0, 25.0] | 19.5 [6.3, 35.6] | 40 |
| `merchant_vat_id` | 85.0 [77.5, 92.5] | 85.0 [77.5, 92.5] | 40 |
| `issue_date` | 35.0 [17.5, 55.0] | 35.0 [17.5, 55.0] | 40 |
| `issue_time` | 52.5 [30.0, 72.5] | 52.5 [30.0, 72.5] | 40 |
| `items` | 0.0 [0.0, 0.0] | 29.0 [15.6, 42.5] | 40 |
| `vat_breakdown` | 17.5 [5.0, 30.0] | 19.5 [7.0, 32.5] | 40 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `vat_total` | 12.5 [2.5, 22.5] | 12.5 [2.5, 22.5] | 40 |
| `total` | 77.5 [60.0, 92.5] | 77.5 [60.0, 92.5] | 40 |
| `payment_method` | 90.0 [70.0, 100.0] | 90.0 [70.0, 100.0] | 40 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.675 [0.597, 0.761] |
| The same, on values actually returned (missing fields excluded) | 0.675 [0.597, 0.761] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | n/a | 0.0 | 0.0 |
| 0.6 | n/a | 0.0 | 0.0 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 10.0 [0.0, 30.0] | 70.0 [40.0, 100.0] |
| 1 | 10 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| 2 | 10 | 0.0 [0.0, 0.0] | 90.0 [70.0, 100.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 50.0 [20.0, 80.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 0.0 [0.0, 0.0] | 66.7 [50.0, 100.0] |
| columns | 20 | 5.0 [0.0, 15.0] | 75.0 [50.0, 95.0] |
| twoline | 8 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| 42 | 36 | 2.8 [0.0, 8.3] | 75.0 [55.6, 91.7] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 6.2 [0.0, 18.8] | 81.2 [62.5, 100.0] |
| DejaVuSansMono.ttf | 8 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 62.5 [50.0, 75.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 62.5 [25.0, 100.0] |

## Speed

- Latency per sample: p50 1.657 s, p95 3.757 s
- Throughput: 0.48 samples/s
- Errors: 0
