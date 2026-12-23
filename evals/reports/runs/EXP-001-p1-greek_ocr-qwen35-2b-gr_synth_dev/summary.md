# Run `EXP-001-p1-greek_ocr-qwen35-2b-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:42:52+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 14.0 [5.0, 24.0] |
| Valid structured output | 98.0 [95.0, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 60.1 [53.7, 66.7] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 59.0 [46.0, 72.0] | 78.1 [69.2, 85.8] | 100 |
| `merchant_vat_id` | 81.0 [76.0, 86.0] | 81.0 [76.0, 86.0] | 100 |
| `issue_date` | 59.0 [43.0, 76.0] | 59.0 [43.0, 76.0] | 100 |
| `issue_time` | 78.0 [65.0, 90.0] | 78.0 [65.0, 90.0] | 100 |
| `items` | 19.0 [8.0, 32.0] | 54.3 [43.6, 63.7] | 100 |
| `vat_breakdown` | 65.0 [56.0, 74.0] | 69.7 [60.8, 78.0] | 100 |
| `net_total` | 10.0 [2.0, 19.0] | 10.0 [2.0, 19.0] | 100 |
| `vat_total` | 56.0 [43.0, 68.0] | 56.0 [43.0, 68.0] | 100 |
| `total` | 34.0 [20.0, 48.0] | 34.0 [20.0, 48.0] | 100 |
| `payment_method` | 88.0 [82.0, 94.0] | 88.0 [82.0, 94.0] | 100 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.920 [0.888, 0.948] |
| The same, on values actually returned (missing fields excluded) | 0.915 [0.881, 0.943] |
| Receipts auto-approved (coverage) | 9.0 [2.0, 17.0] |
| Auto-approved receipts that are fully correct (precision) | 55.6 [20.0, 100.0] |
| Wrong receipts approved anyway | 4.7 [0.0, 10.7] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 50.0 | 10.0 | 5.8 |
| 0.6 | 50.0 | 10.0 | 5.8 |
| 0.7 | 55.6 | 9.0 | 4.7 |
| 0.75 | 55.6 | 9.0 | 4.7 |
| 0.8 | 55.6 | 9.0 | 4.7 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 24.0 [8.0, 40.0] | 24.0 [8.0, 40.0] |
| 1 | 25 | 24.0 [8.0, 40.0] | 48.0 [28.0, 68.0] |
| 2 | 25 | 8.0 [0.0, 20.0] | 44.0 [24.0, 64.0] |
| 3 | 25 | 0.0 [0.0, 0.0] | 20.0 [4.0, 36.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 11.1 [0.0, 27.8] | 22.2 [5.6, 44.4] |
| columns | 44 | 15.9 [0.0, 31.8] | 47.7 [25.0, 70.5] |
| twoline | 20 | 15.0 [0.0, 35.0] | 25.0 [0.0, 55.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 15.3 [5.6, 27.8] | 37.5 [20.8, 55.6] |
| 42 | 28 | 10.7 [0.0, 32.1] | 25.0 [3.6, 50.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 0.0 [0.0, 0.0] | 18.8 [0.0, 56.2] |
| DejaVuSansMono.ttf | 36 | 19.4 [5.6, 38.9] | 38.9 [16.7, 63.9] |
| FreeMonoBold.ttf | 28 | 7.1 [0.0, 21.4] | 28.6 [3.6, 57.1] |
| NimbusMonoPS-Bold.otf | 20 | 25.0 [0.0, 55.0] | 45.0 [20.0, 70.0] |

## Speed

- Latency per sample: p50 2.407 s, p95 3.954 s
- Throughput: 1.65 samples/s
- Errors: 2
