# Run `EXP-001-p1-greek_ocr-qwen35-08b-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:59:42+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 18.0 [8.0, 30.0] |
| Valid structured output | 96.0 [92.0, 99.0] |
| Invented a value for a field not on the receipt | 50.0 [0.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 42.3 [34.9, 48.8] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 37.0 [23.0, 52.0] | 42.2 [27.5, 57.6] | 100 |
| `merchant_vat_id` | 89.0 [84.0, 94.0] | 89.0 [84.0, 94.0] | 100 |
| `issue_date` | 46.0 [30.0, 63.0] | 46.0 [30.0, 63.0] | 100 |
| `issue_time` | 76.0 [62.0, 88.0] | 76.0 [62.0, 88.0] | 100 |
| `items` | 7.0 [0.0, 16.0] | 33.5 [22.7, 45.3] | 100 |
| `vat_breakdown` | 23.0 [14.0, 33.0] | 24.1 [14.3, 34.2] | 100 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 100 |
| `vat_total` | 8.0 [3.0, 15.0] | 8.0 [3.0, 15.0] | 100 |
| `total` | 70.0 [60.0, 80.0] | 70.0 [60.0, 80.0] | 100 |
| `payment_method` | 64.0 [46.0, 82.0] | 64.0 [46.0, 82.0] | 100 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.776 [0.736, 0.812] |
| The same, on values actually returned (missing fields excluded) | 0.762 [0.723, 0.799] |
| Receipts auto-approved (coverage) | 1.0 [0.0, 3.0] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 1.2 [0.0, 3.9] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 1.0 | 1.2 |
| 0.6 | 0.0 | 1.0 | 1.2 |
| 0.7 | 0.0 | 1.0 | 1.2 |
| 0.75 | 0.0 | 1.0 | 1.2 |
| 0.8 | 0.0 | 1.0 | 1.2 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 24.0 [8.0, 40.0] | 80.0 [64.0, 96.0] |
| 1 | 25 | 28.0 [12.0, 48.0] | 68.0 [48.0, 84.0] |
| 2 | 25 | 20.0 [8.0, 36.0] | 84.0 [68.0, 96.0] |
| 3 | 25 | 0.0 [0.0, 0.0] | 48.0 [28.0, 68.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 16.7 [0.0, 36.1] | 75.0 [58.3, 91.7] |
| columns | 44 | 18.2 [0.0, 38.6] | 63.6 [47.7, 79.5] |
| twoline | 20 | 20.0 [0.0, 40.0] | 75.0 [60.0, 90.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 20.8 [8.3, 34.7] | 72.2 [59.7, 84.7] |
| 42 | 28 | 10.7 [0.0, 32.1] | 64.3 [46.4, 82.1] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 6.2 [0.0, 18.8] | 37.5 [25.0, 50.0] |
| DejaVuSansMono.ttf | 36 | 19.4 [0.0, 38.9] | 75.0 [58.3, 91.7] |
| FreeMonoBold.ttf | 28 | 17.9 [0.0, 39.3] | 71.4 [53.6, 89.3] |
| NimbusMonoPS-Bold.otf | 20 | 25.0 [0.0, 55.0] | 85.0 [75.0, 95.0] |

## Speed

- Latency per sample: p50 2.020 s, p95 4.515 s
- Throughput: 1.69 samples/s
- Errors: 4
