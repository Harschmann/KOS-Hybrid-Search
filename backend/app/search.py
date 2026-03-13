import json
import pickle
import hnswlib
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

class Searcher:
    def __init__(self, bm25_p="data/index/bm25/index.pkl", vec_p="data/index/vector/index.bin", ids_p="data/index/vector/doc_ids.json", docs_p="data/processed/docs.jsonl"):
        with open(bm25_p, "rb") as f:
            d = pickle.load(f)
            self.bm25 = d["bm25"]
            self.b_ids = d["doc_ids"]
        
        with open(ids_p, "r") as f:
            self.v_ids = json.load(f)

        self.docs = {}
        if Path(docs_p).exists():
            with open(docs_p, "r") as f:
                for l in f:
                    d = json.loads(l)
                    self.docs[d["doc_id"]] = d
            
        self.mod = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
        dim = self.mod.get_sentence_embedding_dimension()
        try:
            self.hnsw = hnswlib.Index(space='l2', dim=dim)
            self.hnsw.load_index(vec_p)
        except Exception as e:
            raise RuntimeError("Semantic index mismatch: Please rebuild the vector index via index.py. Details: " + str(e))

    def _norm(self, x):
        arr = np.array(x)
        mn, mx = arr.min(), arr.max()
        if mx == mn: return np.zeros_like(arr)
        return (arr - mn) / (mx - mn)

    def query(self, q: str, k: int, alpha: float):
        tk = q.lower().split()
        bs = np.array(self.bm25.get_scores(tk))
        emb = self.mod.encode([q], convert_to_numpy=True)
        n = len(self.docs)
        idx, dist = self.hnsw.knn_query(emb, k=n)
        vs = np.zeros(n)
        vs[idx[0]] = dist[0]
        nb, nv = self._norm(bs), self._norm(vs)
        res = []
        for i in range(n):
            did = self.b_ids[i]
            d = self.docs.get(did, {})
            sc = alpha * nb[i] + (1.0 - alpha) * (1.0 - nv[i])
            txt = d.get("text", "")
            res.append({
                "doc_id": did,
                "title": d.get("title", "Unknown"),
                "snip": txt[:150] + "..." if len(txt) > 150 else txt,
                "bm25_score": float(bs[i]),
                "vec_score": float(vs[i]),
                "score": float(sc)
            })
        res.sort(key=lambda x: x["score"], reverse=True)
        res = [r for r in res if r["score"] > 0.0]
        return res[:k]

if __name__ == "__main__":
    s = Searcher()
    print(json.dumps(s.query("test query", k=1, alpha=0.5), indent=2))
