# Run `EXP-001-p1-tesseract_lines-qwen35-2b-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:31:23+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 9.0 [2.0, 18.0] |
| Valid structured output | 97.0 [93.0, 100.0] |
| Invented a value for a field not on the receipt | 87.5 [75.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 58.2 [52.6, 63.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 36.0 [21.0, 52.0] | 50.4 [35.4, 65.1] | 100 |
| `merchant_vat_id` | 39.0 [26.0, 52.0] | 39.0 [26.0, 52.0] | 100 |
| `issue_date` | 69.0 [58.0, 79.0] | 69.0 [58.0, 79.0] | 100 |
| `issue_time` | 84.0 [79.0, 89.0] | 84.0 [79.0, 89.0] | 100 |
| `items` | 9.0 [3.0, 16.0] | 42.2 [35.5, 48.2] | 100 |
| `vat_breakdown` | 31.0 [21.0, 41.0] | 39.7 [30.8, 48.0] | 100 |
| `net_total` | 14.0 [6.0, 23.0] | 14.0 [6.0, 23.0] | 100 |
| `vat_total` | 35.0 [23.0, 47.0] | 35.0 [23.0, 47.0] | 100 |
| `total` | 46.0 [34.0, 58.0] | 46.0 [34.0, 58.0] | 100 |
| `payment_method` | 83.0 [76.0, 89.0] | 83.0 [76.0, 89.0] | 100 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.882 [0.847, 0.915] |
| The same, on values actually returned (missing fields excluded) | 0.873 [0.836, 0.908] |
| Receipts auto-approved (coverage) | 3.0 [0.0, 6.0] |
| Auto-approved receipts that are fully correct (precision) | 33.3 [0.0, 100.0] |
| Wrong receipts approved anyway | 2.2 [0.0, 5.5] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 40.0 | 5.0 | 3.3 |
| 0.6 | 40.0 | 5.0 | 3.3 |
| 0.7 | 33.3 | 3.0 | 2.2 |
| 0.75 | 33.3 | 3.0 | 2.2 |
| 0.8 | 33.3 | 3.0 | 2.2 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 12.0 [0.0, 24.0] | 52.0 [32.0, 72.0] |
| 1 | 25 | 16.0 [4.0, 32.0] | 52.0 [32.0, 72.0] |
| 2 | 25 | 8.0 [0.0, 20.0] | 52.0 [32.0, 72.0] |
| 3 | 25 | 0.0 [0.0, 0.0] | 28.0 [12.0, 48.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 22.2 [5.6, 44.4] | 50.0 [30.6, 69.4] |
| columns | 44 | 2.3 [0.0, 6.8] | 50.0 [31.8, 65.9] |
| twoline | 20 | 0.0 [0.0, 0.0] | 30.0 [5.0, 55.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 11.1 [1.4, 23.6] | 51.4 [37.5, 65.3] |
| 42 | 28 | 3.6 [0.0, 10.7] | 32.1 [14.3, 50.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 6.2 [0.0, 18.8] | 37.5 [12.5, 50.0] |
| DejaVuSansMono.ttf | 36 | 22.2 [5.6, 44.4] | 52.8 [38.9, 69.4] |
| FreeMonoBold.ttf | 28 | 0.0 [0.0, 0.0] | 42.9 [10.7, 71.4] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 45.0 [20.0, 70.0] |

## Speed

- Latency per sample: p50 2.118 s, p95 5.038 s
- Throughput: 1.53 samples/s
- Errors: 3
