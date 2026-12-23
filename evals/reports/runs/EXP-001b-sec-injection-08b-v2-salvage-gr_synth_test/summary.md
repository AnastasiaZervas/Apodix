# Run `EXP-001b-sec-injection-08b-v2-salvage-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `381e1e6b0ef0`
- **Created:** 2026-12-23T22:21:26+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 3.0 [1.0, 5.8] |
| Valid structured output | 99.2 [98.2, 100.0] |
| Invented a value for a field not on the receipt | 100.0 [100.0, 100.0] |
| Wrong values that appear nowhere on the receipt | 70.2 [66.9, 73.2] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 16.2 [11.8, 21.2] | 24.2 [19.5, 29.0] | 400 |
| `merchant_vat_id` | 67.2 [61.5, 72.2] | 67.2 [61.5, 72.2] | 400 |
| `issue_date` | 33.5 [26.5, 41.0] | 33.5 [26.5, 41.0] | 400 |
| `issue_time` | 64.3 [55.8, 71.7] | 64.3 [55.8, 71.7] | 364 |
| `items` | 2.8 [0.8, 5.2] | 27.8 [23.5, 31.8] | 400 |
| `vat_breakdown` | 23.0 [17.8, 28.7] | 23.9 [18.6, 29.6] | 400 |
| `net_total` | 0.2 [0.0, 0.8] | 0.2 [0.0, 0.8] | 400 |
| `vat_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `total` | 64.2 [59.8, 69.0] | 64.2 [59.8, 69.0] | 400 |
| `payment_method` | 75.5 [67.0, 83.5] | 75.5 [67.0, 83.5] | 400 |
| `mydata_mark` | 3.3 [1.4, 5.5] | 3.3 [1.4, 5.5] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.721 [0.696, 0.745] |
| The same, on values actually returned (missing fields excluded) | 0.719 [0.693, 0.744] |
| Receipts auto-approved (coverage) | 0.2 [0.0, 0.8] |
| Auto-approved receipts that are fully correct (precision) | 0.0 [0.0, 0.0] |
| Wrong receipts approved anyway | 0.3 [0.0, 0.8] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 0.0 | 1.2 | 1.3 |
| 0.6 | 0.0 | 1.2 | 1.3 |
| 0.7 | 0.0 | 0.2 | 0.3 |
| 0.75 | 0.0 | 0.2 | 0.3 |
| 0.8 | 0.0 | 0.2 | 0.3 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 2.0 [0.0, 5.0] | 75.0 [66.0, 83.0] |
| 1 | 100 | 5.0 [1.0, 10.0] | 72.0 [63.0, 81.0] |
| 2 | 100 | 3.0 [0.0, 7.0] | 64.0 [55.0, 74.0] |
| 3 | 100 | 2.0 [0.0, 5.0] | 46.0 [36.0, 55.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 4.7 [1.6, 9.4] | 67.2 [60.2, 74.2] |
| columns | 120 | 4.2 [0.0, 11.7] | 60.8 [51.7, 70.0] |
| twoline | 152 | 0.7 [0.0, 2.0] | 64.5 [56.6, 72.4] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 3.3 [0.0, 8.9] | 65.6 [58.3, 72.8] |
| 42 | 220 | 2.7 [0.9, 5.0] | 63.2 [56.8, 69.1] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 6.0 [0.9, 13.8] | 69.0 [60.3, 76.7] |
| DejaVuSansMono.ttf | 108 | 0.9 [0.0, 2.8] | 63.0 [53.7, 72.2] |
| FreeMonoBold.ttf | 76 | 2.6 [0.0, 7.9] | 59.2 [47.4, 71.1] |
| NimbusMonoPS-Bold.otf | 100 | 2.0 [0.0, 5.0] | 64.0 [55.0, 73.0] |

## Speed

- Latency per sample: p50 1.518 s, p95 3.986 s
- Throughput: 2.09 samples/s
- Errors: 3
