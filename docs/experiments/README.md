# Experiments

Two phases. **Phase A** decides how a receipt is read (image to JSON): three pipelines, one experiment each, on the same data and with the same metrics. **Phase B** decides how the assistant finds receipts (the embedding model, then the assistant end to end). Each experiment is set up only after the previous one's results, and each document holds the goal, the procedure, the architecture and data-flow diagrams, the results and the decision.

```mermaid
flowchart LR
    subgraph A["Phase A · reading receipts"]
        e0["EXP-000 · P0<br/>v1: Tesseract + rules"] --> e1["EXP-001 · P1<br/>OCR → text model"]
        e1 --> e2["EXP-002 · P2<br/>photo → vision model"]
        e1 -->|best OCR| e3
        e2 -.->|larger models| e2b["EXP-002b · P2<br/>the whole card"]
        e2 -->|winning VLM| e3["EXP-003 · P3<br/>vision model + OCR cross-check"]
    end
    subgraph B["Phase B · assistant"]
        e4["EXP-004<br/>embedding model"] --> e5["EXP-005<br/>assistant end to end"]
    end
    e3 -->|ADR-0001| e4
    e5 -->|ADR-0002| p4["Serving: vision model on the GPU,<br/>embedding model on the CPU<br/>1–4 users"]
```

| Experiment | Pipeline | Status | Headline |
|---|---|---|---|
| [EXP-000](EXP-000-v1-baseline.md) | P0: Apodix v1 (Tesseract + rules) | Complete | Merchant + date + total right on 12.0 % of Greek receipts; every critical field on 0 % |
| [EXP-001](EXP-001-ocr-then-text-model.md) | P1: OCR (3 on the CPU, PP-OCRv5 Greek on the GPU), then Qwen3.5 0.8B / 2B | ✅ Done (2026-12-23) | PP-OCRv5 Greek (GPU) → Qwen3.5-2B: the only combination through every gate; 11 % of GR-Synth receipts fully right (v1: 0 %), 56 % of SROIE |
| [EXP-001b](EXP-001b-prompt-for-the-winner.md) | P1, the EXP-001 winner: field order, date and total rules, field salvage, one change per stage | ✅ Done (2026-12-23) | Writing the total before the VAT fields doubles fully correct receipts (11 % → 23 %); a worked example in the date rule is copied; tie left to EXP-001c |
| [EXP-001c](EXP-001c-settling-the-prompt.md) | P1: field order (control) against field order + date rule without an example + salvage, compared receipt by receipt | ✅ Done (2026-12-24) | No established gain (+0.5 points [-2.2, 3.2]): the simpler prompt ships, 22.5 % of GR-Synth receipts fully right |
| [EXP-002](EXP-002-vision-model.md) | P2: the photo straight into a vision-language model, no OCR | ✅ Done (2026-12-27) | Qwen3.5-2B reading the photo: 48.0 % of GR-Synth receipts fully right, +25.5 points [15.8, 34.8] over the shipped P1, at the same speed |
| [EXP-002b](EXP-002b-whole-card.md) | P2 with the whole card: Qwen3.5-4B, Qwen3.5-2B uncompressed, NuExtract3 | Defined; decision rule fixed before the run | – |
| [EXP-003](EXP-003-vision-with-ocr-crosscheck.md) | P3: VLM + independent OCR, per-field confidence | Planned | – |
| EXP-004 | Phase B: embedding model for the assistant's search | Planned after phase A | – |
| EXP-005 | Phase B: the assistant end to end (Claude + MCP + search) | Planned after EXP-004 | – |

**The constraint behind every candidate list.** In production the extraction model and the embedding model used by the assistant's search share one RTX 3070 Ti (8 GB, about 7.5 GB usable) with room for three concurrent users. A model that does not fit next to the embedding model is not tested. Until phase B picks the embedding model, phase A budgets with the larger candidate (Qwen3-Embedding-0.6B, about 2.1 GB), so a phase A winner fits whichever embedding wins. **Changed 2026-12-27, from EXP-002b on:** the embedding model runs on the CPU (llama.cpp) and the vision model gets the whole card. The memory budget per model is in [`docker/vllm/profiles.yaml`](../../docker/vllm/profiles.yaml).

## Measurement protocol (every experiment)

Accuracy and speed are measured the same way in every experiment, by the same harness, so numbers from
different experiments can be compared.

**Accuracy.** Every field of every receipt is scored against the ground truth. The primary metric is the
share of receipts with every critical field correct (merchant, ΑΦΜ, date, total). Every number carries a
95 % bootstrap interval (2,000 resamples); on GR-Synth the four degradation levels of a receipt are
resampled together. Decisions are made on GR-Synth test; GR-Synth dev is for checks only.

**Speed.** Two regimes, because they answer different questions:

| | One user (latency) | Capacity (throughput) |
|---|---|---|
| Question | How long does one person wait for one receipt? | How many receipts per second can the machine take? |
| Receipts | A fixed probe: the same 40 GR-Synth test receipts in every stage (the first 10 of each degradation level, by id) | Every receipt of every dataset |
| Concurrency | One request at a time, nothing else running | The stage's workers (4 for model stages) |
| Warm-up | 3 receipts first, not measured (model loading, kernel compilation, caches) | 3 receipts first, not measured |
| Reported | p50 and p95 with 95 % bootstrap intervals | receipts per second, with the concurrency |

* **Per step and end to end.** Every model call records its time (`llm_s`) and every OCR read its own (`ocr_s`). A pipeline that replays cached OCR transcripts (P1, P3) gets its end-to-end latency per receipt: the OCR stage's probe time on that receipt plus the model stage's probe time (`end_to_end.json`). For P3, where the OCR runs while the model works, the OCR time overlaps the model time.
* **Per device.** An engine that can run on the CPU and on the GPU is measured on both (EXP-001: `ppocr_el` and `greek_ocr`), since the choice trades speed against GPU memory.
* **Cold start.** The time until a model server answers (`startup_s`).
* **Resources.** Peak RAM of the server container (cgroup `memory.peak`, which includes reclaimable page cache) or of the process for in-process GPU engines, and GPU memory in use.
* **Hardware fingerprint.** CPU, threads, RAM, GPU, driver and the git commit are written into every report.
* **Load.** Several concurrent users (1–4) on the final serving stack are measured in the serving step (P4), not here.

**Results tables are generated, not typed**: `python evals/summarize_experiment.py EXP-00N` builds them
from the reports, and they are pasted into the experiment's document with the analysis.

How to run an experiment: [`docs/runbooks/gpu-experiments.md`](../runbooks/gpu-experiments.md).
