# Run `EXP-001-p1-tesseract_lines-qwen35-2b-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:40:19+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 2.5 [0.0, 7.5] |
| Valid structured output | 97.5 [92.5, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 60.0 [50.7, 70.7] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 22.5 [7.5, 42.5] | 43.8 [27.8, 61.0] | 40 |
| `merchant_vat_id` | 47.5 [27.5, 65.0] | 47.5 [27.5, 65.0] | 40 |
| `issue_date` | 45.0 [20.0, 67.5] | 45.0 [20.0, 67.5] | 40 |
| `issue_time` | 80.0 [75.0, 87.5] | 80.0 [75.0, 87.5] | 40 |
| `items` | 0.0 [0.0, 0.0] | 41.8 [30.7, 52.4] | 40 |
| `vat_breakdown` | 37.5 [20.0, 55.0] | 51.2 [38.5, 63.7] | 40 |
| `net_total` | 2.5 [0.0, 7.5] | 2.5 [0.0, 7.5] | 40 |
| `vat_total` | 32.5 [15.0, 50.0] | 32.5 [15.0, 50.0] | 40 |
| `total` | 40.0 [25.0, 55.0] | 40.0 [25.0, 55.0] | 40 |
| `payment_method` | 90.0 [82.5, 97.5] | 90.0 [82.5, 97.5] | 40 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.864 [0.771, 0.928] |
| The same, on values actually returned (missing fields excluded) | 0.857 [0.753, 0.926] |
| Receipts auto-approved (coverage) | 5.0 [0.0, 15.0] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 5.1 [0.0, 15.8] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 16.7 | 15.0 | 12.8 |
| 0.6 | 16.7 | 15.0 | 12.8 |
| 0.7 | 0.0 | 5.0 | 5.1 |
| 0.75 | 0.0 | 5.0 | 5.1 |
| 0.8 | 0.0 | 5.0 | 5.1 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 10.0 [0.0, 30.0] | 60.0 [30.0, 90.0] |
| 1 | 10 | 0.0 [0.0, 0.0] | 50.0 [20.0, 80.0] |
| 2 | 10 | 0.0 [0.0, 0.0] | 30.0 [0.0, 60.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 20.0 [0.0, 50.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 0.0 [0.0, 0.0] | 16.7 [0.0, 25.0] |
| columns | 20 | 0.0 [0.0, 0.0] | 50.0 [25.0, 70.0] |
| twoline | 8 | 12.5 [0.0, 25.0] | 50.0 [50.0, 50.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 0.0 [0.0, 0.0] | 50.0 [50.0, 50.0] |
| 42 | 36 | 2.8 [0.0, 8.3] | 38.9 [19.4, 55.6] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 0.0 [0.0, 0.0] | 37.5 [25.0, 50.0] |
| DejaVuSansMono.ttf | 8 | 12.5 [0.0, 25.0] | 50.0 [50.0, 50.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 75.0 [75.0, 75.0] |

## Speed

- Latency per sample: p50 2.054 s, p95 4.315 s
- Throughput: 0.45 samples/s
- Errors: 1
