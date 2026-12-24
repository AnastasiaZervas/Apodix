# Run `EXP-001-p1-tesseract_lines-qwen35-08b-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:47:55+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 9.0 [3.0, 16.0] |
| Valid structured output | 95.0 [91.0, 99.0] |
| Invented a value for a field not on the receipt | 50.0 [0.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 52.6 [46.3, 58.8] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 15.0 [6.0, 27.0] | 23.3 [12.8, 36.0] | 100 |
| `merchant_vat_id` | 67.0 [58.0, 75.0] | 67.0 [58.0, 75.0] | 100 |
| `issue_date` | 72.0 [62.0, 81.0] | 72.0 [62.0, 81.0] | 100 |
| `issue_time` | 84.0 [79.0, 89.0] | 84.0 [79.0, 89.0] | 100 |
| `items` | 2.0 [0.0, 5.0] | 23.4 [16.3, 31.3] | 100 |
| `vat_breakdown` | 8.0 [4.0, 13.0] | 12.9 [7.8, 18.2] | 100 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 100 |
| `vat_total` | 5.0 [1.0, 10.0] | 5.0 [1.0, 10.0] | 100 |
| `total` | 63.0 [52.0, 73.0] | 63.0 [52.0, 73.0] | 100 |
| `payment_method` | 64.0 [46.0, 82.0] | 64.0 [46.0, 82.0] | 100 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.783 [0.746, 0.817] |
| The same, on values actually returned (missing fields excluded) | 0.769 [0.735, 0.801] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 1.0 | 1.1 |
| 0.6 | 0.0 | 1.0 | 1.1 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 25 | 0.0 [0.0, 0.0] | 64.0 [44.0, 84.0] |
| 1 | 25 | 16.0 [4.0, 32.0] | 80.0 [64.0, 92.0] |
| 2 | 25 | 20.0 [8.0, 36.0] | 76.0 [60.0, 92.0] |
| 3 | 25 | 0.0 [0.0, 0.0] | 32.0 [16.0, 52.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 11.1 [2.8, 25.0] | 58.3 [41.7, 75.0] |
| columns | 44 | 9.1 [0.0, 22.7] | 65.9 [50.0, 81.8] |
| twoline | 20 | 5.0 [0.0, 15.0] | 65.0 [45.0, 75.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 9.7 [2.8, 19.4] | 61.1 [50.0, 72.2] |
| 42 | 28 | 7.1 [0.0, 21.4] | 67.9 [50.0, 85.7] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 6.2 [0.0, 18.8] | 50.0 [25.0, 81.2] |
| DejaVuSansMono.ttf | 36 | 16.7 [5.6, 30.6] | 75.0 [63.9, 86.1] |
| FreeMonoBold.ttf | 28 | 7.1 [0.0, 21.4] | 50.0 [28.6, 71.4] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 70.0 [60.0, 75.0] |

## Speed

- Latency per sample: p50 1.894 s, p95 6.598 s
- Throughput: 1.57 samples/s
- Errors: 5
