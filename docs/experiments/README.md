# Experiments

Two phases. **Phase A** decides how a receipt is read (image to JSON): three pipelines, one experiment each, on the same data and with the same metrics. **Phase B** decides how the assistant finds receipts (the embedding model, then the assistant end to end). Each experiment is set up only after the previous one's results, and each document holds the goal, the procedure, the architecture and data-flow diagrams, the results and the decision.

```mermaid
flowchart LR
    subgraph A["Phase A · reading receipts"]
        e0["EXP-000 · P0<br/>v1: Tesseract + rules"] --> e1["EXP-001 · P1<br/>OCR → text model"]
        e1 --> e2["EXP-002 · P2<br/>photo → vision model"]
        e1 -->|best OCR| e3
        e2 -->|winning VLM| e3["EXP-003 · P3<br/>vision model + OCR cross-check"]
    end
    subgraph B["Phase B · assistant"]
        e4["EXP-004<br/>embedding model"] --> e5["EXP-005<br/>assistant end to end"]
    end
    e3 -->|ADR-0001| e4
    e5 -->|ADR-0002| p4["Serving: both winners on one 8 GB GPU<br/>1–4 users, vLLM and Ollama"]
```

| Experiment | Pipeline | Status | Headline |
|---|---|---|---|
| [EXP-000](EXP-000-v1-baseline.md) | P0: Apodix v1 (Tesseract + rules) | Complete | Merchant + date + total right on 12.0 % of Greek receipts; every critical field on 0 % |
| [EXP-001](EXP-001-ocr-then-text-model.md) | P1: OCR (3 on the CPU, PP-OCRv5 Greek on the GPU), then Qwen3.5 0.8B / 2B | Smoke test of the new OCR, then the full run | – |
| [EXP-002](EXP-002-vision-model.md) | P2: vision-language model | Planned | – |
| [EXP-003](EXP-003-vision-with-ocr-crosscheck.md) | P3: VLM + independent OCR, per-field confidence | Planned | – |
| EXP-004 | Phase B: embedding model for the assistant's search | Planned after phase A | – |
| EXP-005 | Phase B: the assistant end to end (Claude + MCP + search) | Planned after EXP-004 | – |

**The constraint behind every candidate list.** In production the extraction model and the embedding model used by the assistant's search share one RTX 3070 Ti (8 GB, about 7.5 GB usable) with room for three concurrent users. A model that does not fit next to the embedding model is not tested. Until phase B picks the embedding model, phase A budgets with the larger candidate (Qwen3-Embedding-0.6B, about 2.1 GB), so a phase A winner fits whichever embedding wins. The memory budget per model is in [`docker/vllm/profiles.yaml`](../../docker/vllm/profiles.yaml).

How to run an experiment: [`docs/runbooks/gpu-experiments.md`](../runbooks/gpu-experiments.md).
