#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

echo "🚀 Starting KOS Search Engine setup..."

# 1. Setup Python Virtual Environment
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

echo "🔄 Activating virtual environment..."
source .venv/bin/activate

echo "📥 Installing backend dependencies..."
pip install -r requirements.txt

# 2. Data Ingestion & Indexing (Run only if artifacts are missing)
if [ ! -f "data/index/bm25/bm25_index.pkl" ] || [ ! -f "data/index/vector/hnsw_index.bin" ]; then
    echo "🔨 Indexes not found. Building indexes from corpus..."
    # Assuming your raw data is already in data/raw
    python -m backend.app.ingest --input data/raw --out data/processed/docs.jsonl
    python -m backend.app.index --input data/processed/docs.jsonl
else
    echo "✅ Indexes found. Skipping build step."
fi

# 3. Setup Frontend
echo "💻 Setting up frontend..."
cd frontend
if [ ! -d "node_modules" ]; then
    echo "📥 Installing frontend dependencies..."
    npm install
fi
cd ..

# 4. Process Management (Trap Ctrl+C to kill both servers)
trap 'echo -e "\n🛑 Shutting down KOS Search Engine..."; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0' SIGINT SIGTERM

# 5. Launch Services
echo "🌐 Starting Backend API..."
uvicorn backend.app.main:app --host 0.0.0.0 --port 8080 &
BACKEND_PID=$!

echo "🎨 Starting Frontend UI..."
cd frontend && npm run dev &
FRONTEND_PID=$!

echo ""
echo "====================================================="
echo "✨ KOS Search Engine is LIVE!"
echo "👉 Frontend UI: http://localhost:5173"
echo "👉 Backend API: http://localhost:8080"
echo "====================================================="
echo "Press Ctrl+C to cleanly stop all services."

# Wait for background processes to finish (keeps the script running)
wait