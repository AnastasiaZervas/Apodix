# Run `EXP-001c-p1-2b-v3-salvage-latency`

- **Predictor:** `ocr_llm`
- **Dataset:** `gr_synth_test` (generator v1.0, seed 2000), 40 samples
- **Code:** `87f88361c71c`
- **Created:** 2026-12-24T16:34:06+00:00

Values are percentages with 95 % bootstrap confidence intervals in brackets.

## Headline

| Metric | Value |
|---|---:|
| Receipts with every critical field correct | 15.0 [0.0, 30.0] |
| Valid structured output | 100.0 [100.0, 100.0] |
| Invented a value for a field not on the receipt | n/a |
| Wrong values that appear nowhere on the receipt | 38.4 [26.5, 51.5] |

## Per field

| Field | Accuracy | Score | n |
|---|---:|---:|---:|
| `merchant_name` | 30.0 [10.0, 52.5] | 54.3 [32.9, 74.1] | 40 |
| `merchant_vat_id` | 77.5 [70.0, 85.0] | 77.5 [70.0, 85.0] | 40 |
| `issue_date` | 47.5 [25.0, 67.5] | 47.5 [25.0, 67.5] | 40 |
| `issue_time` | 67.5 [42.5, 87.5] | 67.5 [42.5, 87.5] | 40 |
| `items` | 2.5 [0.0, 7.5] | 58.4 [49.9, 64.9] | 40 |
| `vat_breakdown` | 62.5 [52.5, 72.5] | 65.0 [57.5, 72.5] | 40 |
| `net_total` | 5.0 [0.0, 12.5] | 5.0 [0.0, 12.5] | 40 |
| `vat_total` | 37.5 [10.0, 67.5] | 37.5 [10.0, 67.5] | 40 |
| `total` | 90.0 [80.0, 100.0] | 90.0 [80.0, 100.0] | 40 |
| `payment_method` | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 40 |
| `mydata_mark` | 55.0 [35.0, 72.5] | 55.0 [35.0, 72.5] | 40 |

## Confidence

Per-field confidence on the critical fields (40 receipts). A receipt is auto-approved when every critical field reaches 0.75.

| Metric | Value |
|---|---:|
| Separates right from wrong fields (AUROC, 0.5 = chance) | 0.722 [0.666, 0.785] |
| The same, on values actually returned (missing fields excluded) | 0.722 [0.666, 0.785] |
| Receipts auto-approved (coverage) | 7.5 [0.0, 15.0] |
| Auto-approved receipts that are fully correct (precision) | 33.3 [0.0, 100.0] |
| Wrong receipts approved anyway | 5.9 [0.0, 13.9] |

| Threshold | Precision | Coverage | Wrong approved |
|---:|---:|---:|---:|
| 0.5 | 25.0 | 10.0 | 8.8 |
| 0.6 | 25.0 | 10.0 | 8.8 |
| 0.7 | 33.3 | 7.5 | 5.9 |
| 0.75 | 33.3 | 7.5 | 5.9 |
| 0.8 | 33.3 | 7.5 | 5.9 |
| 0.9 | n/a | 0.0 | 0.0 |
| 1.0 | n/a | 0.0 | 0.0 |

## By severity

| severity | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 0 | 10 | 20.0 [0.0, 50.0] | 100.0 [100.0, 100.0] |
| 1 | 10 | 30.0 [0.0, 60.0] | 100.0 [100.0, 100.0] |
| 2 | 10 | 10.0 [0.0, 30.0] | 90.0 [70.0, 100.0] |
| 3 | 10 | 0.0 [0.0, 0.0] | 70.0 [40.0, 100.0] |

## By layout

| layout | n | All critical correct | Total correct |
|---|---:|---:|---:|
| classic | 12 | 16.7 [0.0, 50.0] | 91.7 [75.0, 100.0] |
| columns | 20 | 10.0 [0.0, 30.0] | 85.0 [65.0, 100.0] |
| twoline | 8 | 25.0 [0.0, 50.0] | 100.0 [100.0, 100.0] |

## By paper width chars

| paper_width_chars | n | All critical correct | Total correct |
|---|---:|---:|---:|
| 32 | 4 | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| 42 | 36 | 16.7 [0.0, 33.3] | 88.9 [75.0, 100.0] |

## By font

| font | n | All critical correct | Total correct |
|---|---:|---:|---:|
| DejaVuSansMono-Bold.ttf | 16 | 25.0 [0.0, 50.0] | 93.8 [81.2, 100.0] |
| DejaVuSansMono.ttf | 8 | 25.0 [0.0, 50.0] | 100.0 [100.0, 100.0] |
| FreeMonoBold.ttf | 8 | 0.0 [0.0, 0.0] | 87.5 [75.0, 100.0] |
| NimbusMonoPS-Bold.otf | 8 | 0.0 [0.0, 0.0] | 75.0 [50.0, 100.0] |

## Speed

- Latency per sample: p50 2.329 s, p95 4.356 s
- Throughput: 0.41 samples/s
- Errors: 0
