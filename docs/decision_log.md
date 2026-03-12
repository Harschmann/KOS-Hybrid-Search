### Vector Search Library
**Decision:** Used `hnswlib` instead of `faiss-cpu`.
**Rationale:** `faiss-cpu` via pip causes OpenMP segmentation faults on Apple Silicon (M-series Macs). `hnswlib` provides equivalent CPU performance for this scale, is officially supported by the assignment parameters, and compiles reliably across Linux/macOS without heavyweight Conda workarounds.