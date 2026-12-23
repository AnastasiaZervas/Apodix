# Run `EXP-001-p1-tesseract-qwen35-2b-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T19:28:46+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 7.5 [0.0, 17.5] |
| Valid structured output | 95.0 [87.5, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 56.9 [43.7, 69.2] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 30.0 [10.0, 52.5] | 53.2 [33.8, 70.4] | 40 |
| `merchant_vat_id` | 55.0 [35.0, 70.0] | 55.0 [35.0, 70.0] | 40 |
| `issue_date` | 42.5 [25.0, 60.0] | 42.5 [25.0, 60.0] | 40 |
| `issue_time` | 72.5 [67.5, 75.0] | 72.5 [67.5, 75.0] | 40 |
| `items` | 0.0 [0.0, 0.0] | 29.5 [20.9, 38.2] | 40 |
| `vat_breakdown` | 37.5 [25.0, 47.5] | 40.0 [32.5, 47.5] | 40 |
| `net_total` | 7.5 [0.0, 15.0] | 7.5 [0.0, 15.0] | 40 |
| `vat_total` | 25.0 [10.0, 37.5] | 25.0 [10.0, 37.5] | 40 |
| `total` | 27.5 [12.5, 42.5] | 27.5 [12.5, 42.5] | 40 |
| `payment_method` | 67.5 [55.0, 75.0] | 67.5 [55.0, 75.0] | 40 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.922 [0.877, 0.958] |
| The same, on values actually returned (missing fields excluded) | 0.897 [0.848, 0.943] |
| Receipts auto-approved (coverage) | 0.0 [0.0, 0.0] |
| Auto-approved receipts that are fully correct (precision) | n/a |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 7.5 | 8.1 |
| 0.6 | 0.0 | 7.5 | 8.1 |
| 0.7 | n/a | 0.0 | 0.0 |
| 0.75 | n/a | 0.0 | 0.0 |
| 0.8 | n/a | 0.0 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 10.0 [0.0, 30.0] | 40.0 [10.0, 70.0] |
| 1 | 10 | 20.0 [0.0, 50.0] | 50.0 [20.0, 80.0] |
| 2 | 10 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 20.0 [0.0, 50.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 8.3 [0.0, 25.0] | 25.0 [0.0, 50.0] |
| columns | 20 | 0.0 [0.0, 0.0] | 30.0 [10.0, 50.0] |
| twoline | 8 | 25.0 [0.0, 50.0] | 25.0 [0.0, 50.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 0.0 [0.0, 0.0] | 50.0 [50.0, 50.0] |
| 42 | 36 | 8.3 [0.0, 19.4] | 25.0 [11.1, 38.9] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 6.2 [0.0, 18.8] | 31.2 [12.5, 50.0] |
| DejaVuSansMono.ttf | 8 | 25.0 [0.0, 50.0] | 25.0 [0.0, 50.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 25.0 [0.0, 50.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 25.0 [0.0, 50.0] |

## Speed

- Latency per sample: p50 1.679 s, p95 3.503 s
- Throughput: 0.55 samples/s
- Errors: 2
