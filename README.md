# KOS Hybrid Search Engine

## Overview
KOS is a locally-hosted hybrid search engine designed for high-performance retrieval by combining **sparse (BM25)** and **dense (Vector/HNSW)** methods. This project provides a complete end-to-end pipeline from document ingestion and indexing to a modern search interface with real-time telemetry.

### 🎬 Project Walkthrough Video
**[Click here to watch the system demonstration](https://drive.google.com/file/d/1nh-2zrYwSiEE66sN02uaBlY0UF1NGtC-/view?usp=sharing)**

## Quickstart
Launch the full stack (FastAPI backend and React frontend) using the provided orchestration script:

```bash
./up.sh
```

*This script manages dependency installation, starts the backend on port 8080, and launches the frontend on port 5173.*

## Architecture & Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **Frontend:** React, TailwindCSS, Vite
- **Lexical Search:** `rank-bm25`
- **Vector Search:** `hnswlib` (HNSW for efficient similarity search)
- **Embeddings:** `sentence-transformers`
- **Data & Telemetry:** Pandas, SQLite, JSONL
- **DevOps:** Git for version tracking and automated evaluation logging

## Database Schema (SQLite)
Telemetry and request logs are stored locally in `data/metrics/search_logs.db` with the following schema:
- `id` (INTEGER PRIMARY KEY)
- `q` (TEXT) - The search query
- `k` (INTEGER) - Top K results requested
- `alpha` (REAL) - Hybrid weight used
- `lat_ms` (REAL) - Request latency in milliseconds
- `res_cnt` (INTEGER) - Number of results returned
- `err` (TEXT) - Error messages (if any)


## Project Structure
- **/backend**: FastAPI application core, search logic (`search.py`), and indexing scripts.
- **/frontend**: React source code, Tailwind configuration, and dashboard components.
- **/data**:
  - `raw/`: Source `.txt` files.
  - `processed/`: Normalized JSONL documents.
  - `index/`: Pre-built BM25 and Vector index files.
  - `metrics/`: SQLite search logs and experiment results (CSV).
  - `eval/`: Query sets and ground-truth relevance labels (qrels).
- **/docs**: Decision logs (`decision_log.md`), codex entries, and break-fix records.

## Key Features
- **Tunable Alpha Slider:** Seamlessly blend BM25 and Vector search results in real-time to optimize for keyword precision vs. semantic meaning.
- **Telemetry Dashboard:** Integrated monitoring of search latency, query volume trends, and nDCG performance metrics.
- **Automated Evaluation Harness:** Built-in benchmarking tools to measure Recall, MRR, and nDCG across different model iterations.
- **Hybrid Reranking:** Combines scores from disparate retrieval methods using weighted normalization.

## Manual CLI Operations
You can execute the lifecycle stages manually using the following commands:

### 1. Ingest Documents
Convert raw text files into the system-standard JSONL format:
```bash
python -m backend.app.ingest --input data/raw --out data/processed/docs.jsonl
```

### 2. Build Indices
Generate both the BM25 lexical index and the HNSW vector index:
```bash
python -m backend.app.index --input data/processed/docs.jsonl
```

### 3. Automated Evaluation
Run the evaluation suite against ground-truth labels:
```bash
python -m backend.app.eval --queries data/eval/queries.jsonl --qrels data/eval/qrels.json --alpha 0.5
```

### 4. Run Unit Tests
Execute the pytest suite to verify API endpoints and regression safety:
```bash
python -m pytest backend/tests/
```

### 5. Start Services Manually
**Backend:**
```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port 8080 --reload
```

**Frontend:**
```bash
cd frontend && npm run dev
```
