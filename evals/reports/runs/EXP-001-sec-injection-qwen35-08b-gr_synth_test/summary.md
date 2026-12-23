# Run `EXP-001-sec-injection-qwen35-08b-gr_synth_test`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 400 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T20:09:18+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 5.8 [2.8, 9.0] |
| Valid structured output | 94.8 [92.2, 97.0] |
| Invented a value for a field not on the receipt | 72.2 [54.2, 87.5] |
| Wrong values that appear nowhere on the receipt | 50.4 [47.4, 53.3] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 16.8 [12.2, 21.5] | 27.2 [22.5, 32.2] | 400 |
| `merchant_vat_id` | 78.0 [74.5, 81.5] | 78.0 [74.5, 81.5] | 400 |
| `issue_date` | 36.0 [29.2, 42.8] | 36.0 [29.2, 42.8] | 400 |
| `issue_time` | 65.4 [57.4, 73.1] | 65.4 [57.4, 73.1] | 364 |
| `items` | 2.2 [0.5, 4.5] | 26.1 [21.6, 30.5] | 400 |
| `vat_breakdown` | 21.0 [16.0, 26.5] | 22.5 [17.5, 28.3] | 400 |
| `net_total` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 400 |
| `vat_total` | 6.2 [3.2, 9.8] | 6.2 [3.2, 9.8] | 400 |
| `total` | 68.5 [62.5, 74.5] | 68.5 [62.5, 74.5] | 400 |
| `payment_method` | 72.5 [64.0, 80.2] | 72.5 [64.0, 80.2] | 400 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 364 |

## Confidence

Per-field confidence on the critical fields (400 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.712 [0.686, 0.736] |
| The same, on values actually returned (missing fields excluded) | 0.695 [0.669, 0.721] |
| Receipts auto-approved (coverage) | 0.2 [0.0, 0.8] |
| Auto-approved receipts that are fully correct (precision) | 100.0 [100.0, 100.0] |
| Wrong receipts approved anyway | 0.0 [0.0, 0.0] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 50.0 | 0.5 | 0.3 |
| 0.6 | 50.0 | 0.5 | 0.3 |
| 0.7 | 100.0 | 0.2 | 0.0 |
| 0.75 | 100.0 | 0.2 | 0.0 |
| 0.8 | 100.0 | 0.2 | 0.0 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 100 | 7.0 [2.0, 13.0] | 76.0 [67.0, 85.0] |
| 1 | 100 | 10.0 [4.0, 16.0] | 81.0 [73.0, 89.0] |
| 2 | 100 | 5.0 [1.0, 10.0] | 71.0 [62.0, 80.0] |
| 3 | 100 | 1.0 [0.0, 3.0] | 46.0 [36.0, 56.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 128 | 6.2 [1.6, 11.7] | 62.5 [51.6, 72.7] |
| columns | 120 | 7.5 [1.7, 15.8] | 63.3 [52.5, 74.2] |
| twoline | 152 | 3.9 [0.7, 9.2] | 77.6 [69.1, 85.5] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 180 | 5.0 [1.1, 10.0] | 71.7 [62.8, 80.0] |
| 42 | 220 | 6.4 [2.7, 10.9] | 65.9 [57.7, 73.6] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 116 | 11.2 [3.4, 19.8] | 73.3 [62.9, 82.8] |
| DejaVuSansMono.ttf | 108 | 4.6 [0.9, 10.2] | 59.3 [43.5, 73.1] |
| FreeMonoBold.ttf | 76 | 2.6 [0.0, 7.9] | 67.1 [56.6, 76.3] |
| NimbusMonoPS-Bold.otf | 100 | 3.0 [0.0, 6.0] | 74.0 [64.0, 84.0] |

## Speed

- Latency per sample: p50 1.719 s, p95 5.237 s
- Throughput: 1.75 samples/s
- Errors: 21
