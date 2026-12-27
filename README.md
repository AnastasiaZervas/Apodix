<div align="center">

<img src="v1-android/design_assets/apodix_app_icon.png" alt="Apodix logo" width="110" />

# Apodix

**Receipt scanning and expense tracking for Greek receipts.**

[![Backend CI (v2)](https://github.com/AnastasiaZervas/Apodix/actions/workflows/backend-v2.yml/badge.svg)](https://github.com/AnastasiaZervas/Apodix/actions/workflows/backend-v2.yml)
[![Mobile CI (v2)](https://github.com/AnastasiaZervas/Apodix/actions/workflows/mobile-v2.yml/badge.svg)](https://github.com/AnastasiaZervas/Apodix/actions/workflows/mobile-v2.yml)
[![Android CI (v1)](https://github.com/AnastasiaZervas/Apodix/actions/workflows/android-v1.yml/badge.svg)](https://github.com/AnastasiaZervas/Apodix/actions/workflows/android-v1.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

</div>

---

This repository holds both generations of Apodix. They live together on purpose: v1 is the baseline that v2 is measured against.

| | Apodix v1 | Apodix v2 |
|---|---|---|
| **What** | Offline Android app | Self-hosted AI receipt understanding, with an Android app that reaches it over WireGuard |
| **How it reads a receipt** | On-device Tesseract OCR + hand-written rules (regex) | PP-OCRv5 Greek OCR, then a small language model (Qwen3.5-2B, 4-bit) served with vLLM, all on one 8 GB GPU. The same model reading the photo directly is available as a setting, and reads more than twice as many Greek receipts fully right |
| **Trust** | Whatever the rules matched | Every field validated (ΑΦΜ checksum, VAT arithmetic, totals) and given a confidence score; uncertain fields go to human review |
| **Status** | Released, `v1.0.0` | Pre-release `v2.0.0-alpha.2`: reading pipeline, API and phone app working end to end; vision model measured (EXP-002) |
| **Folder** | [`v1-android/`](v1-android/) | [`backend/`](backend/), [`evals/`](evals/), [`mobile/`](mobile/), [`docker/`](docker/) |

## Why a v2

v1 works well on the receipts its rules were written for, but rule-based extraction breaks on new layouts, faded thermal paper and skewed photos. v2 replaces the rules with AI models running entirely on local hardware, so receipts never leave the machine.

The choice of model and pipeline is measured, not guessed. Every candidate architecture (OCR + rules, OCR → LLM, end-to-end vision-language model, and a model cross-checked by an independent OCR) is evaluated on the same datasets with the same metrics, with v1's logic as the baseline. The decision is recorded as an architecture decision record (ADR), together with the experiment reports.

## Results at a glance

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/benchmarks/progress-dark.svg">
  <img alt="Bar chart: receipts with every critical field right, from v1 to the shipped v2 and the vision model, on three datasets" src="docs/benchmarks/progress-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/benchmarks/fields-dark.svg">
  <img alt="Heatmap: how often each of the 11 fields is right, per pipeline, on Greek test receipts" src="docs/benchmarks/fields-light.svg">
</picture>

The same 2B model reading the photo instead of an OCR transcript gets every critical field right on **48.0 %** of Greek test receipts, against 22.5 % for the shipped pipeline (+25.5 points [15.8, 34.8], receipt by receipt), at the same speed. Half the receipts still need a correction, mostly the ΑΦΜ or the merchant name, and every receipt still goes to a person for review.

More charts (damaged photos, accuracy against speed, planted instructions), each with its table: [docs/benchmarks.md](docs/benchmarks.md).

## Experiments

| ID | Question | Result |
|---|---|---|
| [EXP-000](docs/experiments/EXP-000-v1-baseline.md) | How well does v1 read receipts, and why does it fail? | v1 reads 5 of 11 fields. Merchant, date and total are all right on 12 % of synthetic Greek receipts (59 % with perfect OCR), and the total on 2 % of faded photos |
| [EXP-001](docs/experiments/EXP-001-ocr-then-text-model.md) | P1: OCR, then a small text model on the GPU. Which OCR and which model? | PP-OCRv5 Greek → Qwen3.5-2B, the only pair passing every gate: all critical fields right on 11 % of GR-Synth, 56 % of SROIE, 14 % of CORD; 2.4 s per receipt; no planted instruction gets a receipt approved |
| [EXP-001b](docs/experiments/EXP-001b-prompt-for-the-winner.md) | Can the prompt fix the winner's errors? | Writing the total before the VAT fields doubles fully correct receipts (11 % → 23 %), totals 52 % → 92 %; a worked example in a rule gets copied into receipts |
| [EXP-001c](docs/experiments/EXP-001c-settling-the-prompt.md) | Settle the prompt: field order alone, or with a new date rule and salvage? | No established gain (+0.5 points [-2.2, 3.2], paired), so the simpler `extract-v1-order` ships; last prompt change before the vision model (EXP-002) |
| [EXP-002](docs/experiments/EXP-002-vision-model.md) | P2: the photo straight into a vision model, no OCR. Which of four that fit in the 4.9 GB left beside the embedding model? | Qwen3.5-2B: all critical fields right on 48 % of GR-Synth (shipped: 22.5 %), 70 % of SROIE, 35 % of CORD; 2.4 s per receipt; fooled by 0.5 % of planted instructions. Two candidates failed the fit check, the 0.8B model the output gate |
| [EXP-002b](docs/experiments/EXP-002b-whole-card.md) | With the embedding model on the CPU and the whole card for vision, does a larger model read better? | Defined, not run: Qwen3.5-4B, Qwen3.5-2B uncompressed, NuExtract3 |

## Known limits, from the first test on real receipts

The numbers above come from synthetic Greek receipts, SROIE and CORD. The first receipts photographed with the
phone app (December 2026) showed what those datasets do not cover:

| Seen | Caught by the checks? | Status |
|---|---|---|
| A date printed with a month name (`01 ΟΚΤ.2026`) read as `2026-10-11`: the day taken from the time `11:40` next to it | Yes: the date is not in the receipt text, so it goes to review | Open: GR-Synth prints numeric dates only |
| Card-terminal slips (POS) are not fiscal receipts: no ΑΦΜ, VAT or ΜΑΡΚ | Yes: the missing ΑΦΜ sends them to review | Open: to be recognised as their own kind |
| Other numbers written as the ΜΑΡΚ (a card's last digits, a batch number) | No: the ΜΑΡΚ is not a critical field | Fixed: a ΜΑΡΚ shorter than 12 digits is dropped |
| An impossible time (`10:68`) | No | Fixed: dropped by the parser, refused in a correction |
| An invoice's net amount written as the total (12.02 instead of 14.90) | Yes: net + VAT ≠ total | Known: the field order costs the VAT fields ([EXP-001b](docs/experiments/EXP-001b-prompt-for-the-winner.md), finding 7) |
| A taxi receipt's tariff subtotal written as the net amount (6.81 instead of 7.62) | Yes, but the review flag lands on the total, which was right: only critical fields are scored | Open: point a failed sum at the field the other checks do not support |
| A taxi receipt has two times (trip start and end) and the driver as the business; the start time and a meter line were taken | No | Open: no such layout in GR-Synth |

The confirmation run through the API (1–3 users, [EXP-001c](docs/experiments/EXP-001c-settling-the-prompt.md#confirmation-of-the-shipped-pipeline-2026-12-24))
found one more, on synthetic receipts:

| Seen | Caught by the checks? | Status |
|---|---|---|
| Every receipt approved without a check had a wrong merchant name: an OCR misread (`ΛΙΜΑΝΙ` → `AIANI`) the model copied, approved because it was "seen in OCR" | No: the transcript was the model's own input, so finding the name there proved nothing | Fixed: in P1 the transcript is no longer evidence, and a word mixing Greek and Latin letters goes to review. Every P1 receipt now waits for the person |
| CORD amounts read a thousand times too small (`11.000` rupiah → 11.0): all scaled alike, so the sums check out | No | Open: Greek receipts print two decimals |

The two parser fixes change only how new readings are cleaned (`backend/app/llm/parse.py`); the stored predictions of past
experiments are scored as they were written.

## Roadmap (v2)

| Milestone | Scope | Status |
|---|---|---|
| M1 | Backend core: extraction schema, Greek fiscal validators, per-field confidence | Done |
| M2 | Evaluation harness, datasets, synthetic Greek receipt generator, v1 baseline | Done |
| M3 | Pipeline strategies and experiment matrix on the GPU | P1 (OCR → text model) done: EXP-001, 001b, 001c. P2 (vision model) done: EXP-002; larger models (EXP-002b) and P3 next |
| M4 | Serving: extraction and embedding models together on 8 GB, multi-user load test | P1 confirmed through the API at 1–3 users: 2.4–2.8 s a receipt, GPU peak 7.47 of 8.0 GB; to repeat with the final model |
| M5 | Mobile app (Expo, TypeScript) and API | Working on a phone over WireGuard (`v2.0.0-alpha.1`) |
| Phase B | The assistant: embedding choice (EXP-004), search and questions over your receipts (EXP-005) | Planned |

## Repository layout

```
Apodix/
├── v1-android/   Apodix v1: Kotlin / Jetpack Compose app (frozen at v1.0.0)
├── backend/      v2 API (FastAPI), extraction pipeline, validators, confidence
├── evals/        v2 datasets, metrics, experiment runner, reports, benchmark charts
├── docker/       v2 model serving (vLLM profiles)
├── scripts/      data download, synthetic receipts, model server start/stop
├── mobile/       v2 Android app (Expo, React Native, TypeScript)
└── docs/         experiment reports, benchmarks, runbooks
```

## Development (v2)

Requires Python 3.11. No GPU is needed for the unit tests.

```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/ruff check backend evals scripts
.venv/bin/pytest
```

Evaluation data (about 450 MB, test splits only) is pinned by commit hash and checksum in [`data/MANIFEST.yaml`](data/MANIFEST.yaml). One command downloads, verifies and converts it:

```bash
.venv/bin/python scripts/fetch_data.py          # or: --only cord|sroie|greek_lines
```

No public dataset of Greek receipts exists, so v2 also generates one: GR-SynthReceipts, synthetic receipts with exact ground truth (valid ΑΦΜ, VAT analysis, ΜΑΡΚ and QR), each rendered at four degradation levels from a clean scan to a faded, creased photo:

```bash
.venv/bin/python scripts/generate_gr_synth.py     # dev: 25 receipts, test: 100 (x4 levels)
```

Evaluate a strategy on a dataset. Every run writes a report (`summary.md`, `metrics.json`, and `config.json` with the commit, dataset revision and settings) to `evals/reports/runs/`. The reference predictors `oracle` (returns the ground truth, must score 100 %) and `empty` (must score 0 %) check the harness itself:

```bash
.venv/bin/python evals/run_eval.py --strategy oracle --dataset gr_synth_test
```

### Run it: the API and the phone app

```bash
scripts/serve.sh start qwen35-2b-text --reserve-gb 2.6   # the text model on the GPU, room left for the OCR
cd backend && APODIX_HOST=<WireGuard address> APODIX_API_TOKEN=<token> ../.venv/bin/python -m app.api
```

To read with the vision model of EXP-002 instead (no OCR step):

```bash
scripts/serve.sh start qwen35-2b
cd backend && APODIX_STRATEGY=vlm APODIX_LLM_MODEL=qwen35-2b \
  APODIX_HOST=<WireGuard address> APODIX_API_TOKEN=<token> ../.venv/bin/python -m app.api
```

It becomes the default, or not, in ADR-0001 after EXP-003.

The API listens only on the WireGuard address and every request needs the token. Building the Android app (a
release APK, locally, no cloud account) is described in [`mobile/README.md`](mobile/README.md).

## Versioning

Tags follow [Semantic Versioning](https://semver.org/): `v1.x` is the Android app and `v2.x` the AI rebuild. Each v2 milestone ships as a pre-release (`v2.0.0-alpha.N`). Release notes are published in [GitHub Releases](https://github.com/AnastasiaZervas/Apodix/releases).

## License

[MIT](LICENSE)
