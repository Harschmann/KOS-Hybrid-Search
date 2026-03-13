# Architectural Decision Log

## 1. Vector Search Library
**Decision:** Used `hnswlib` instead of `faiss-cpu`.
**Rationale:** `faiss-cpu` via pip causes OpenMP segmentation faults on Apple Silicon (M-series Macs). `hnswlib` provides equivalent CPU performance for this scale, is officially supported by the assignment parameters, and compiles reliably across Linux/macOS without heavyweight Conda workarounds.

## 2. Hybrid Score Normalization Strategy
**Context:** BM25 produces unbounded lexical scores, while the HNSW vector search produces cosine distances. To combine these using an `alpha` slider, they must be on the same scale.
**Considered Alternatives:**
1. **Z-Score Normalization (Standardization):** Subtracting the mean and dividing by the standard deviation. 
2. **Min-Max Normalization:** Scaling all scores strictly between 0.0 and 1.0 using `(score - min) / (max - min)`.
**Decision:** We chose **Min-Max Normalization**. 
**Justification:** Z-Score assumes scores are normally distributed, which is rarely true for top-K retrieval results. Min-Max guarantees that both the BM25 and Vector scores are strictly bounded between 0.0 and 1.0. This makes the `alpha` parameter mathematically sound and perfectly intuitive for the UI slider.

## 3. Telemetry and Storage
**Decision:** `SQLite`
**Rationale:** SQLite is built directly into Python's standard library. It requires zero configuration, fits perfectly into the `./up.sh` single-command startup constraint, and easily handles the relational data required for the dashboard (Zero-result queries, latency percentiles, request volume).

## 4. Evaluation Harness
**Decision:** Dynamic Ground Truth Generation.
**Rationale:** Instead of hardcoding fake metrics, the `make_eval_data.py` script dynamically samples the live Wikipedia corpus. It uses the exact document titles as queries, establishing an objective 1-to-1 ground truth mapping. This ensures the evaluation pipeline scales naturally.