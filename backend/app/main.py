import time
import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.app.search import Searcher
from backend.app.db import init_db

app = FastAPI()
db_p = "data/metrics/search_logs.db"
init_db(db_p)
searcher = Searcher()

class SearchReq(BaseModel):
    q: str
    k: int = 10
    alpha: float = 0.5

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    conn = sqlite3.connect(db_p)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM logs")
    cnt = c.fetchone()[0]
    conn.close()
    return f"total_requests {cnt}"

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
