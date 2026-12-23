# Run `EXP-001-p1-ppocr_el-qwen35-2b-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T20:03:59+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 0.0 [0.0, 0.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 51.5 [40.0, 62.8] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 30.0 [10.0, 52.5] | 51.3 [28.6, 72.7] | 40 |
| `merchant_vat_id` | 75.0 [65.0, 85.0] | 75.0 [65.0, 85.0] | 40 |
| `issue_date` | 45.0 [22.5, 67.5] | 45.0 [22.5, 67.5] | 40 |
| `issue_time` | 67.5 [42.5, 87.5] | 67.5 [42.5, 87.5] | 40 |
| `items` | 2.5 [0.0, 7.5] | 57.4 [45.6, 67.9] | 40 |
| `vat_breakdown` | 65.0 [52.5, 75.0] | 69.0 [61.5, 75.0] | 40 |
| `net_total` | 5.0 [0.0, 15.0] | 5.0 [0.0, 15.0] | 40 |
| `vat_total` | 55.0 [30.0, 77.5] | 55.0 [30.0, 77.5] | 40 |
| `total` | 55.0 [37.5, 72.5] | 55.0 [37.5, 72.5] | 40 |
| `payment_method` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 40 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.821 [0.760, 0.877] |
| The same, on values actually returned (missing fields excluded) | 0.821 [0.760, 0.877] |
| Receipts auto-approved (coverage) | 10.0 [0.0, 22.5] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 10.0 [0.0, 22.5] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 10.0 | 10.0 |
| 0.6 | 0.0 | 10.0 | 10.0 |
| 0.7 | 0.0 | 10.0 | 10.0 |
| 0.75 | 0.0 | 10.0 | 10.0 |
| 0.8 | 0.0 | 10.0 | 10.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 0.0 [0.0, 0.0] | 50.0 [20.0, 80.0] |
| 1 | 10 | 0.0 [0.0, 0.0] | 70.0 [40.0, 100.0] |
| 2 | 10 | 0.0 [0.0, 0.0] | 50.0 [20.0, 80.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 50.0 [20.0, 80.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 0.0 [0.0, 0.0] | 50.0 [25.0, 100.0] |
| columns | 20 | 0.0 [0.0, 0.0] | 70.0 [60.0, 75.0] |
| twoline | 8 | 0.0 [0.0, 0.0] | 25.0 [0.0, 50.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 0.0 [0.0, 0.0] | 75.0 [75.0, 75.0] |
| 42 | 36 | 0.0 [0.0, 0.0] | 52.8 [33.3, 72.2] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 0.0 [0.0, 0.0] | 68.8 [37.5, 93.8] |
| DejaVuSansMono.ttf | 8 | 0.0 [0.0, 0.0] | 25.0 [0.0, 50.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 50.0 [25.0, 75.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 62.5 [50.0, 75.0] |

## Speed

- Latency per sample: p50 2.278 s, p95 4.328 s
- Throughput: 0.42 samples/s
- Errors: 0
