import json
import argparse
import numpy as np
import pandas as pd
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from backend.app.search import Searcher

def get_git_hash():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"]).decode().strip()
    except:
        return "no-git"

def dcg(rels, k=10):
    rels = np.asarray(rels, dtype=float)[:k]
    if rels.size:
        return np.sum(rels / np.log2(np.arange(2, rels.size + 2)))
    return 0.0

def ndcg(res_ids, qrels, k=10):
    rels = [1 if i in qrels else 0 for i in res_ids]
    idcg = dcg(sorted([1]*len(qrels), reverse=True), k)
    if not idcg: return 0.0
    return dcg(rels, k) / idcg

def mrr(res_ids, qrels, k=10):
    for i, rid in enumerate(res_ids[:k]):
        if rid in qrels:
            return 1.0 / (i + 1)
    return 0.0

def recall(res_ids, qrels, k=10):
    hits = len([i for i in res_ids[:k] if i in qrels])
    return hits / len(qrels) if qrels else 0.0

def run_eval(q_p, r_p, alpha=0.5, k=10):
    s = Searcher()
    with open(r_p, "r") as f: qrels = json.load(f)
    qs = []
    with open(q_p, "r") as f:
        for l in f: qs.append(json.loads(l))

    met = {"ndcg": [], "recall": [], "mrr": []}
    for q_obj in qs:
        qid, q_txt = q_obj["qid"], q_obj["q"]
        res = s.query(q_txt, k=k, alpha=alpha)
        r_ids = [r["doc_id"] for r in res]
        rel_set = qrels.get(qid, {})
        
        met["ndcg"].append(ndcg(r_ids, rel_set, k))
        met["recall"].append(recall(r_ids, rel_set, k))
        met["mrr"].append(mrr(r_ids, rel_set, k))

    avg = {m: np.mean(v) for m, v in met.items()}
    
    # Log to CSV
    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "git": get_git_hash(),
        "alpha": alpha,
        "ndcg": avg["ndcg"],
        "recall": avg["recall"],
        "mrr": avg["mrr"]
    }
    csv_p = Path("data/metrics/experiments.csv")
    df = pd.DataFrame([row])
    df.to_csv(csv_p, mode='a', index=False, header=not csv_p.exists())
    print(f"Eval results: {avg}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--queries", default="data/eval/queries.jsonl")
    p.add_argument("--qrels", default="data/eval/qrels.json")
    p.add_argument("--alpha", type=float, default=0.5)
    args = p.parse_args()
    run_eval(args.queries, args.qrels, args.alpha)
