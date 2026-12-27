# EXP-003: vision model with an independent OCR cross-check (P3)

| | |
|---|---|
| **Status** | Planned. EXP-002's reader is Qwen3.5-2B (48.0 % of GR-Synth test receipts fully right); [EXP-002b](EXP-002b-whole-card.md) may still replace it. The stack is confirmed after that. |
| **Configuration** | `evals/experiments/EXP-003.yaml` (created when the stack is confirmed) |
| **Question** | Can every critical field get a confidence score that tells which receipts can be accepted without a human look, and how many receipts can be auto-approved at a given precision? |
| **Inputs** | The winning VLM of EXP-002 and the best CPU OCR engine of EXP-001 |

## Goal

A model that is right on 90 % of receipts is still wrong on one in ten, and the user does not know which one. P3 keeps the VLM's answer and adds evidence the model cannot talk its way past:

- **Validators:** the ΑΦΜ check digit, VAT rate × net = VAT, net + VAT = total, the sum of the items.
- **Independent OCR:** is the value the VLM wrote actually visible in an OCR transcript made without the model?
- **Optional second pass:** the same VLM at a different image size; do the two answers agree?

The evidence becomes a confidence per critical field. A receipt is auto-approved when every critical field reaches the threshold; the others go to the user to check. The experiment measures how good that confidence is: AUROC, and precision and coverage of auto-approval.

## Constraint: what has to fit on the GPU

The OCR runs on the CPU, so on the GPU EXP-003 needs exactly what EXP-002 needs: the VLM next to the embedding model. The second pass uses the same model, so it adds no memory.

| VLM (winner of EXP-002) | + Qwen3-Embedding-0.6B | + multilingual-e5-small |
|---|---:|---:|
| Qwen3.5-0.8B | ~4.9 GB | ~4.0 GB |
| Qwen3.5-2B | ~5.6 GB | ~4.7 GB |

## Architecture

```mermaid
flowchart LR
    subgraph host["Desktop (Debian 12)"]
        data[("Datasets with ground truth")]
        runner["run_matrix.py<br/>--experiment EXP-003"]
        subgraph cpu["CPU"]
            ocr["Best OCR engine of EXP-001<br/>transcripts reused from EXP-001"]
        end
        serve["serve.py"]
        reports[("Reports + calibration")]
        subgraph gpu["Docker container · vLLM · RTX 3070 Ti"]
            vlm["Winning VLM of EXP-002"]
        end
    end
    data -->|receipts| runner
    runner -->|start / stop| serve
    serve -->|docker run| gpu
    runner -->|photo| vlm
    vlm -->|receipt JSON| runner
    ocr -->|transcript as evidence| runner
    runner -->|scores + confidence| reports
```

The OCR transcripts already exist from EXP-001 and are replayed by image hash, so EXP-003 spends no time on OCR.

## Data flow

```mermaid
flowchart TB
    img["Receipt photo"] --> vlm["VLM pass 1<br/>longest side 1,600 px"]
    img -.->|optional| vlm2["VLM pass 2<br/>longest side 1,024 px"]
    img --> ocr[("OCR transcript<br/>from EXP-001")]
    vlm --> ext["Extraction: 11 fields"]
    ext --> val["Validators<br/>ΑΦΜ · VAT · totals"]
    ext --> vis["Value visible in the OCR text?"]
    ocr --> vis
    vlm2 -.-> agree["Do the two passes agree?"]
    ext -.-> agree
    val --> conf["Confidence per critical field"]
    vis --> conf
    agree -.-> conf
    conf --> gate{"Every critical field<br/>above the threshold?"}
    gate -->|yes| auto["Auto-approved"]
    gate -->|no| review["To the user for review"]
    conf --> calib[("Calibration: AUROC,<br/>precision and coverage")]
```

## Procedure (proposed)

| Stage | Reader | Evidence |
|---|---|---|
| `p3-<vlm>-<ocr>` | winning VLM of EXP-002 | validators + OCR of EXP-001 |
| `p3-<vlm>-<ocr>-2pass` | same | + second VLM pass at 1,024 px |

Smoke test first, then the full run. Primary metrics: precision of auto-approved receipts and the share of receipts auto-approved (coverage), at the threshold chosen on GR-Synth dev and reported on GR-Synth test.

## Results

Pending.

## Log

| Date | Change |
|---|---|
| 2026-12-22 | Planned: the winning VLM of EXP-002 with the best CPU OCR of EXP-001, with and without a second pass. |
