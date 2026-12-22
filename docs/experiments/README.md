# Experiments

Apodix v2 reads receipts with one of three pipelines. Each is measured in its own experiment, on the same data and with the same metrics, and the next experiment is set up only after the previous one's results. Each document holds the goal, the procedure, the architecture and data-flow diagrams, the results and the decision.

```mermaid
flowchart LR
    e0["EXP-000 · P0<br/>v1: Tesseract + rules"] --> e1["EXP-001 · P1<br/>CPU OCR → text model"]
    e1 -->|best OCR| e3
    e1 --> e2["EXP-002 · P2<br/>photo → vision model"]
    e2 -->|winning VLM| e3["EXP-003 · P3<br/>vision model + OCR cross-check"]
    e3 --> p4["Serving: winner + embedding<br/>on one 8 GB GPU, 1–4 users"]
```

| Experiment | Pipeline | Status | Headline |
|---|---|---|---|
| [EXP-000](EXP-000-v1-baseline.md) | P0: Apodix v1 (Tesseract + rules) | Complete | Merchant + date + total right on 12.0 % of Greek receipts; every critical field on 0 % |
| [EXP-001](EXP-001-ocr-then-text-model.md) | P1: CPU OCR, then Qwen3.5 0.8B / 2B | Smoke test passed; full run next | – |
| [EXP-002](EXP-002-vision-model.md) | P2: vision-language model | Planned | – |
| [EXP-003](EXP-003-vision-with-ocr-crosscheck.md) | P3: VLM + independent OCR, per-field confidence | Planned | – |

**The constraint behind every candidate list.** In production the extraction model and the embedding model used by the assistant's search share one RTX 3070 Ti (8 GB, about 7.5 GB usable) with room for three concurrent users. A model that does not fit next to the embedding model is not tested. The memory budget per model is in [`docker/vllm/profiles.yaml`](../../docker/vllm/profiles.yaml).

How to run an experiment: [`docs/runbooks/gpu-experiments.md`](../runbooks/gpu-experiments.md).
