import time
import sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.app.search import Searcher
from backend.app.db import init_db

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
db_p = "data/metrics/search_logs.db"
init_db(db_p)
try:
    conn = sqlite3.connect(db_p)
    conn.execute("ALTER TABLE logs ADD COLUMN user_id TEXT DEFAULT 'anonymous'")
    conn.commit()
    conn.close()
except sqlite3.OperationalError:
    pass
searcher = Searcher()

class SearchReq(BaseModel):
    q: str
    k: int = 10
    alpha: float = 0.5

@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0", "commit": "placeholder_hash"}

@app.get("/metrics")
def metrics():
    conn = sqlite3.connect(db_p)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM logs")
    cnt = c.fetchone()[0]
    conn.close()
    return f"total_requests {cnt}"

import pandas as pd
import numpy as np

@app.get("/api/dashboard")
def get_dash():
    conn = sqlite3.connect(db_p)
    c = conn.cursor()
    c.execute("SELECT COUNT(*), q FROM logs GROUP BY q ORDER BY COUNT(*) DESC LIMIT 5")
    top_q = [{"q": r[1], "n": r[0]} for r in c.fetchall()]
    
    c.execute("SELECT COUNT(*), q FROM logs WHERE res_cnt = 0 GROUP BY q ORDER BY COUNT(*) DESC LIMIT 5")
    zero_q = [{"q": r[1], "n": r[0]} for r in c.fetchall()]

    c.execute("SELECT lat_ms FROM logs WHERE err IS NULL ORDER BY lat_ms")
    lats = [r[0] for r in c.fetchall()]
    vol = len(lats)
    p50 = float(np.percentile(lats, 50)) if lats else 0
    p95 = float(np.percentile(lats, 95)) if lats else 0
    conn.close()

    tr = []
    csv_p = "data/metrics/experiments.csv"
    if Path(csv_p).exists():
        df = pd.read_csv(csv_p)
        tr = df[["ts", "ndcg"]].tail(10).to_dict("records")
    
    return {"vol": vol, "top_q": top_q, "zero_q": zero_q, "p50": p50, "p95": p95, "trend": tr}

@app.get("/api/logs")
def get_logs():
    conn = sqlite3.connect(db_p)
    c = conn.cursor()
    c.execute("SELECT id, q, lat_ms, err, res_cnt FROM logs ORDER BY id DESC LIMIT 50")
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "q": r[1], "lat_ms": r[2], "err": r[3], "res_cnt": r[4]} for r in rows]

@app.post("/search")
def search(req: SearchReq):
    t0 = time.time()
    err = None
    res = []
    try:
        res = searcher.query(req.q, req.k, req.alpha)
    except Exception as e:
        err = str(e)
    
    lat_ms = (time.time() - t0) * 1000
    
    conn = sqlite3.connect(db_p)
    c = conn.cursor()
    c.execute(
        "INSERT INTO logs (q, k, alpha, lat_ms, res_cnt, err) VALUES (?, ?, ?, ?, ?, ?)",
        (req.q, req.k, req.alpha, lat_ms, len(res), err)
    )
    conn.commit()
    conn.close()

    if err:
        raise HTTPException(status_code=500, detail=err)
    
    return {"results": res, "latency_ms": lat_ms}
