# Run `EXP-001-p1-tesseract_lines-qwen35-08b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:51:42+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 6.5 [4.0, 9.2] |
| Valid structured output | 96.2 [94.2, 98.0] |
| Invented a value for a field not on the receipt | 70.8 [52.8, 87.5] |
| Wrong values that appear nowhere on the receipt | 52.3 [48.9, 55.9] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 17.5 [12.5, 22.8] | 26.4 [21.1, 32.1] | 400 |
| `merchant_vat_id` | 62.5 [57.5, 67.2] | 62.5 [57.5, 67.2] | 400 |
| `issue_date` | 69.2 [64.2, 74.0] | 69.2 [64.2, 74.0] | 400 |
| `issue_time` | 84.3 [81.3, 87.4] | 84.3 [81.3, 87.4] | 364 |
| `items` | 3.0 [1.0, 5.2] | 26.6 [22.7, 30.3] | 400 |
| `vat_breakdown` | 10.2 [6.8, 14.0] | 15.5 [11.7, 19.4] | 400 |
| `net_total` | 0.2 [0.0, 0.8] | 0.2 [0.0, 0.8] | 400 |
| `vat_total` | 7.0 [4.5, 9.8] | 7.0 [4.5, 9.8] | 400 |
| `total` | 60.8 [55.5, 65.5] | 60.8 [55.5, 65.5] | 400 |
| `payment_method` | 75.5 [67.8, 82.2] | 75.5 [67.8, 82.2] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.786 [0.768, 0.803] |
| The same, on values actually returned (missing fields excluded) | 0.775 [0.757, 0.794] |
| Receipts auto-approved (coverage) | 0.2 [0.0, 0.8] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 0.3 [0.0, 0.8] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 0.5 | 0.5 |
| 0.6 | 0.0 | 0.5 | 0.5 |
| 0.7 | 0.0 | 0.2 | 0.3 |
| 0.75 | 0.0 | 0.2 | 0.3 |
| 0.8 | 0.0 | 0.2 | 0.3 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 6.0 [2.0, 11.0] | 59.0 [49.0, 68.0] |
| 1 | 100 | 10.0 [5.0, 16.0] | 77.0 [68.0, 85.0] |
| 2 | 100 | 8.0 [3.0, 14.0] | 78.0 [70.0, 86.0] |
| 3 | 100 | 2.0 [0.0, 5.0] | 29.0 [20.0, 38.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 8.6 [3.1, 15.6] | 53.1 [44.5, 62.5] |
| columns | 120 | 5.8 [1.7, 10.8] | 57.5 [47.5, 68.3] |
| twoline | 152 | 5.3 [2.0, 9.2] | 69.7 [62.5, 75.7] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 4.4 [1.7, 7.8] | 66.7 [59.4, 73.3] |
| 42 | 220 | 8.2 [4.1, 12.7] | 55.9 [48.6, 62.7] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 9.5 [3.4, 15.5] | 58.6 [48.3, 68.1] |
| DejaVuSansMono.ttf | 108 | 12.0 [5.6, 19.4] | 63.9 [52.8, 75.0] |
| FreeMonoBold.ttf | 76 | 0.0 [0.0, 0.0] | 55.3 [44.7, 65.8] |
| NimbusMonoPS-Bold.otf | 100 | 2.0 [0.0, 5.0] | 64.0 [56.0, 71.0] |

## Speed

- Latency per sample: p50 1.677 s, p95 4.795 s
- Throughput: 1.79 samples/s
- Errors: 15
