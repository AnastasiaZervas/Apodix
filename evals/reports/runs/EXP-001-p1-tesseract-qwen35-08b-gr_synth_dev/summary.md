# Run `EXP-001-p1-tesseract-qwen35-08b-gr_synth_dev`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_dev` (generator v1.0, seed 1000), 100 samples
- **Code:** `e5e1fcb01602`
- **Created:** 2026-12-23T18:38:33+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 10.0 [4.0, 17.0] |
| Valid structured output | 88.0 [82.0, 93.0] |
| Invented a value for a field not on the receipt | 37.5 [0.0, 75.0] |
| Wrong values that appear nowhere on the receipt | 57.9 [52.1, 63.7] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 22.0 [12.0, 33.0] | 26.6 [16.8, 37.0] | 100 |
| `merchant_vat_id` | 55.0 [47.0, 62.0] | 55.0 [47.0, 62.0] | 100 |
| `issue_date` | 55.0 [46.0, 63.0] | 55.0 [46.0, 63.0] | 100 |
| `issue_time` | 64.0 [59.0, 70.0] | 64.0 [59.0, 70.0] | 100 |
| `items` | 6.0 [1.0, 12.0] | 25.0 [18.8, 31.3] | 100 |
| `vat_breakdown` | 10.0 [5.0, 16.0] | 10.9 [5.4, 16.8] | 100 |
| `net_total` | 1.0 [0.0, 3.0] | 1.0 [0.0, 3.0] | 100 |
| `vat_total` | 1.0 [0.0, 3.0] | 1.0 [0.0, 3.0] | 100 |
| `total` | 40.0 [32.0, 48.0] | 40.0 [32.0, 48.0] | 100 |
| `payment_method` | 46.0 [33.0, 59.0] | 46.0 [33.0, 59.0] | 100 |
| `mydata_mark` | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 92 |

## Confidence

Per-field confidence on the critical fields (100 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.866 [0.843, 0.892] |
| The same, on values actually returned (missing fields excluded) | 0.835 [0.809, 0.864] |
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
| 0 | 25 | 20.0 [4.0, 36.0] | 72.0 [52.0, 88.0] |
| 1 | 25 | 16.0 [4.0, 32.0] | 72.0 [52.0, 88.0] |
| 2 | 25 | 4.0 [0.0, 12.0] | 16.0 [4.0, 32.0] |
| 3 | 25 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 36 | 16.7 [5.6, 30.6] | 41.7 [27.8, 52.8] |
| columns | 44 | 6.8 [0.0, 15.9] | 36.4 [25.0, 45.5] |
| twoline | 20 | 5.0 [0.0, 15.0] | 45.0 [20.0, 65.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 72 | 11.1 [2.8, 20.8] | 41.7 [31.9, 51.4] |
| 42 | 28 | 7.1 [0.0, 17.9] | 35.7 [21.4, 46.4] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 0.0 [0.0, 0.0] | 25.0 [6.2, 43.8] |
| DejaVuSansMono.ttf | 36 | 25.0 [11.1, 38.9] | 50.0 [41.7, 58.3] |
| FreeMonoBold.ttf | 28 | 3.6 [0.0, 10.7] | 28.6 [14.3, 42.9] |
| NimbusMonoPS-Bold.otf | 20 | 0.0 [0.0, 0.0] | 50.0 [35.0, 65.0] |

## Speed

- Latency per sample: p50 1.215 s, p95 4.094 s
- Throughput: 2.42 samples/s
- Errors: 12
