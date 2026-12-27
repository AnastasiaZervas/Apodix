# Confirmation run `CONFIRM-qwen35-2b-text-extract-v1-order`

Pipeline: ppocr_el -> qwen35-2b-text, prompt extract-v1-order, salvage False. Ballast for the embedding model: 2.1 GB. Text server ready after 97.5 s.

| Users | One receipt p50 (s) | p95 (s) | Throughput (receipts/s) | All critical correct | Auto-approved | Approved but wrong |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2.41 [1.97, 2.70] | 4.54 | 0.40 | 4/40 | 3 | 3 |
| 2 | 2.68 [2.16, 2.96] | 4.56 | 0.70 | 4/40 | 3 | 3 |
| 3 | 2.81 [2.33, 3.16] | 4.87 | 0.94 | 4/40 | 2 | 2 |

GPU memory (card total, GB): before 0.36, with the ballast 2.62, with the text server 5.68, peak under load 7.47 of 8.0.
Peak RAM of this process (API + OCR): 1.64 GB; text server container: {'ram_peak_gb': 5.4, 'ram_limit_gb': 6.0, 'gpu_used_gb': 7.47}.

Approved but wrong (users: receipt: field gold → read):

- 1: grs-test-0003-s1: merchant_name 'CAFE BAR ΛΙΜΑΝΙ' → 'CAFE BAR AIANI'
- 1: grs-test-0000-s2: merchant_name 'MINI MARKET ΑΝΑΤΟΛΗ' → 'MINI MARKET ANATOΛH'
- 1: grs-test-0002-s2: merchant_name 'ΕΝΔΥΜΑΤΑ ΚΑΡΑΓΙΑΝΝΗΣ' → 'ΕΝΑΥΜΑΤΑ ΚΑΡΑΓΙΑΜΜΕΣ'
- 2: grs-test-0003-s1: merchant_name 'CAFE BAR ΛΙΜΑΝΙ' → 'CAFE BAR AIANI'
- 2: grs-test-0000-s2: merchant_name 'MINI MARKET ΑΝΑΤΟΛΗ' → 'MINI MARKET ANATOΛH'
- 2: grs-test-0002-s2: merchant_name 'ΕΝΔΥΜΑΤΑ ΚΑΡΑΓΙΑΝΝΗΣ' → 'ΕΝΑΥΜΑΤΑ ΚΑΡΑΓΙΑΜΜΕΣ'
- 3: grs-test-0003-s1: merchant_name 'CAFE BAR ΛΙΜΑΝΙ' → 'CAFE BAR AIANI'
- 3: grs-test-0002-s2: merchant_name 'ΕΝΔΥΜΑΤΑ ΚΑΡΑΓΙΑΝΝΗΣ' → 'ΕΝΑΥΜΑΤΑ ΚΑΡΑΓΙΑΜΜΕΣ'
