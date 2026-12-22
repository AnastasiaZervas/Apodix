# EXP-002: the photo straight into a vision-language model (P2)

| | |
|---|---|
| **Status** | Planned. The stack is confirmed after the results of [EXP-001](EXP-001-ocr-then-text-model.md). |
| **Configuration** | `evals/experiments/EXP-002.yaml` (created when the stack is confirmed) |
| **Question** | If one vision-language model (VLM) reads the photo and writes the receipt JSON directly, with no OCR step, does it beat OCR + text model (EXP-001) at the same GPU memory? |
| **Baselines** | [EXP-000](EXP-000-v1-baseline.md) (v1) and the winner of EXP-001 |

## Goal

P1 (EXP-001) can only be as good as its OCR: a letter the OCR misreads is lost before the model sees it. A VLM sees the pixels itself, including the layout (which amount is next to ΣΥΝΟΛΟ, which block is the VAT analysis). This experiment measures whether that is worth it on Greek receipts, especially faded ones (degradation levels 2 and 3), where v1 collapsed.

## Constraint: what has to fit on the GPU

As in every experiment, the model must fit on the 8 GB card next to the embedding model, with room for three users. A VLM also loads its vision encoder, and every image costs about 1,300 tokens of KV cache.

| Candidate (proposed) | Alone | + Qwen3-Embedding-0.6B (~2.1 GB) | + multilingual-e5-small (~1.2 GB) |
|---|---:|---:|---:|
| Qwen3.5-0.8B (bf16, with vision) | ~2.8 GB | ~4.9 GB | ~4.0 GB |
| Qwen3.5-2B (AWQ 4-bit, with vision) | ~3.5 GB | ~5.6 GB | ~4.7 GB |

**Do not fit next to the embedding model** (catalogue in [`docker/vllm/profiles.yaml`](../../docker/vllm/profiles.yaml)): Qwen3.5-4B (~5.6 GB alone), Qwen3-VL-2B FP8 (~6.2 GB: its KV cache is in every layer), Qwen3-VL-4B, NuExtract-2.0-2B, NuExtract3.

## Architecture

```mermaid
flowchart LR
    subgraph host["Desktop (Debian 12)"]
        data[("Datasets with ground truth")]
        runner["run_matrix.py<br/>--experiment EXP-002"]
        serve["serve.py<br/>GPU and RAM checks"]
        reports[("Reports + serving.json")]
        hf[("Model cache")]
        subgraph gpu["Docker container · vLLM · RTX 3070 Ti"]
            vlm["Qwen3.5 0.8B or 2B<br/>vision encoder + language model"]
        end
    end
    data -->|receipts| runner
    runner -->|start / stop| serve
    serve -->|docker run| gpu
    hf -.->|weights| vlm
    runner -->|photo + prompt + JSON schema| vlm
    vlm -->|receipt JSON| runner
    runner -->|scores| reports
```

There is no OCR and no CPU stage: the whole read happens on the GPU, in one model call per receipt.

## Data flow

```mermaid
flowchart TB
    img["Receipt photo"] --> prep["Resize: longest side ≤ 1,600 px<br/>JPEG, base64"]
    prep --> prompt["Prompt extract-v1 for images"]
    prompt --> vlm["VLM on vLLM<br/>guided decoding: receipt JSON schema"]
    vlm --> parse["Parse and repair JSON · 11 fields"]
    parse --> checks["Validators: ΑΦΜ · VAT · totals"]
    checks --> score["Score against ground truth"]
    truth[("Ground truth")] --> score
    score --> out[("metrics.json · summary.md")]
```

Same prompt version, schema, validators and scoring as EXP-001. The only change is the reader, so the two experiments compare directly.

## Procedure (proposed)

| Stage | Model | Measures |
|---|---|---|
| `p2-qwen35-08b` | Qwen3.5-0.8B with vision | extraction |
| `p2-qwen35-2b` | Qwen3.5-2B with vision | extraction |

Smoke test first (5 receipts per stage), then the full run on GR-Synth dev and test, SROIE and CORD. Metrics and decision rule as in EXP-001: *all critical fields correct* on GR-Synth test; within the confidence intervals, the smaller model wins. The winner is the reader of EXP-003.

## Results

Pending.

## Log

| Date | Change |
|---|---|
| 2026-12-22 | Planned. Proposed candidates: Qwen3.5-0.8B and 2B with vision, the two VLMs that fit next to the embedding model. |
