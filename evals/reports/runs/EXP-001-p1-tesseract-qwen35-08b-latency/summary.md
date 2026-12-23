# Run `EXP-001-p1-tesseract-qwen35-08b-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:45:15+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 7.5 [0.0, 17.5] |
| Valid structured output | 92.5 [85.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 51.2 [44.4, 58.0] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 12.5 [2.5, 22.5] | 22.7 [8.8, 38.8] | 40 |
| `merchant_vat_id` | 60.0 [50.0, 70.0] | 60.0 [50.0, 70.0] | 40 |
| `issue_date` | 67.5 [60.0, 75.0] | 67.5 [60.0, 75.0] | 40 |
| `issue_time` | 70.0 [62.5, 75.0] | 70.0 [62.5, 75.0] | 40 |
| `items` | 5.0 [0.0, 15.0] | 29.3 [20.6, 37.4] | 40 |
| `vat_breakdown` | 10.0 [0.0, 20.0] | 11.2 [2.5, 21.2] | 40 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `vat_total` | 2.5 [0.0, 7.5] | 2.5 [0.0, 7.5] | 40 |
| `total` | 50.0 [42.5, 57.5] | 50.0 [42.5, 57.5] | 40 |
| `payment_method` | 77.5 [57.5, 92.5] | 77.5 [57.5, 92.5] | 40 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.824 [0.786, 0.867] |
| The same, on values actually returned (missing fields excluded) | 0.802 [0.765, 0.845] |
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
| 0 | 10 | 10.0 [0.0, 30.0] | 80.0 [50.0, 100.0] |
| 1 | 10 | 20.0 [0.0, 50.0] | 90.0 [70.0, 100.0] |
| 2 | 10 | 0.0 [0.0, 0.0] | 20.0 [0.0, 50.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 10.0 [0.0, 30.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 0.0 [0.0, 0.0] | 50.0 [50.0, 50.0] |
| columns | 20 | 15.0 [0.0, 35.0] | 55.0 [50.0, 65.0] |
| twoline | 8 | 0.0 [0.0, 0.0] | 37.5 [25.0, 50.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 25.0 [25.0, 25.0] | 50.0 [50.0, 50.0] |
| 42 | 36 | 5.6 [0.0, 16.7] | 50.0 [41.7, 58.3] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 18.8 [0.0, 43.8] | 50.0 [50.0, 50.0] |
| DejaVuSansMono.ttf | 8 | 0.0 [0.0, 0.0] | 37.5 [25.0, 50.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 62.5 [50.0, 75.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 50.0 [50.0, 50.0] |

## Speed

- Latency per sample: p50 1.323 s, p95 3.439 s
- Throughput: 0.61 samples/s
- Errors: 3
