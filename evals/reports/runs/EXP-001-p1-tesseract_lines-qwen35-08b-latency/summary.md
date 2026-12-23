# Run `EXP-001-p1-tesseract_lines-qwen35-08b-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:57:14+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 0.0 [0.0, 0.0] |
| Valid structured output | 92.5 [85.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 51.4 [41.4, 61.0] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 7.5 [0.0, 17.5] | 18.7 [7.2, 29.6] | 40 |
| `merchant_vat_id` | 65.0 [55.0, 75.0] | 65.0 [55.0, 75.0] | 40 |
| `issue_date` | 70.0 [60.0, 80.0] | 70.0 [60.0, 80.0] | 40 |
| `issue_time` | 77.5 [75.0, 82.5] | 77.5 [75.0, 82.5] | 40 |
| `items` | 0.0 [0.0, 0.0] | 31.3 [19.5, 43.0] | 40 |
| `vat_breakdown` | 7.5 [0.0, 17.5] | 13.2 [5.4, 22.7] | 40 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |
| `vat_total` | 5.0 [0.0, 12.5] | 5.0 [0.0, 12.5] | 40 |
| `total` | 52.5 [37.5, 65.0] | 52.5 [37.5, 65.0] | 40 |
| `payment_method` | 85.0 [70.0, 97.5] | 85.0 [70.0, 97.5] | 40 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.810 [0.767, 0.857] |
| The same, on values actually returned (missing fields excluded) | 0.793 [0.746, 0.848] |
| Receipts auto-approved (coverage) | 2.5 [0.0, 7.5] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 2.5 [0.0, 7.5] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 2.5 | 2.5 |
| 0.6 | 0.0 | 2.5 | 2.5 |
| 0.7 | 0.0 | 2.5 | 2.5 |
| 0.75 | 0.0 | 2.5 | 2.5 |
| 0.8 | 0.0 | 2.5 | 2.5 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 0.0 [0.0, 0.0] | 30.0 [0.0, 60.0] |
| 1 | 10 | 0.0 [0.0, 0.0] | 70.0 [40.0, 100.0] |
| 2 | 10 | 0.0 [0.0, 0.0] | 80.0 [50.0, 100.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 30.0 [0.0, 60.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 0.0 [0.0, 0.0] | 25.0 [0.0, 50.0] |
| columns | 20 | 0.0 [0.0, 0.0] | 60.0 [50.0, 70.0] |
| twoline | 8 | 0.0 [0.0, 0.0] | 75.0 [75.0, 75.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 0.0 [0.0, 0.0] | 75.0 [75.0, 75.0] |
| 42 | 36 | 0.0 [0.0, 0.0] | 50.0 [33.3, 63.9] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 0.0 [0.0, 0.0] | 43.8 [12.5, 68.8] |
| DejaVuSansMono.ttf | 8 | 0.0 [0.0, 0.0] | 75.0 [75.0, 75.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 37.5 [25.0, 50.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 62.5 [50.0, 75.0] |

## Speed

- Latency per sample: p50 1.627 s, p95 5.920 s
- Throughput: 0.43 samples/s
- Errors: 3
