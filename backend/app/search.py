import json
import pickle
import hnswlib
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

class Searcher:
    def __init__(self, bm25_p="data/index/bm25/index.pkl", vec_p="data/index/vector/index.bin", ids_p="data/index/vector/doc_ids.json"):
        with open(bm25_p, "rb") as f:
            d = pickle.load(f)
            self.bm25 = d["bm25"]
            self.b_ids = d["doc_ids"]
        
        with open(ids_p, "r") as f:
            self.v_ids = json.load(f)
            
        self.mod = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
        dim = self.mod.get_sentence_embedding_dimension()
        self.hnsw = hnswlib.Index(space='l2', dim=dim)
        self.hnsw.load_index(vec_p)

    def _norm(self, x):
        arr = np.array(x)
        mn, mx = arr.min(), arr.max()
        if mx == mn: return np.zeros_like(arr)
        return (arr - mn) / (mx - mn)

    def query(self, q: str, k: int, alpha: float):
        # BM25 scores
        tk = q.lower().split()
        b_sc = np.array(self.bm25.get_scores(tk))
        n_b = self._norm(b_sc)

        # Vector scores
        emb = self.mod.encode([q], convert_to_numpy=True)
        v_idx, v_dist = self.hnsw.knn_query(emb, k=len(self.v_ids))
        v_idx, v_dist = v_idx[0], v_dist[0]
        
        # Map HNSW results back to full corpus order for fusion
        v_sc_full = np.zeros(len(self.v_ids))
        v_sc_full[v_idx] = v_dist
        # Invert distance: 1.0 - norm_dist (lower distance is better)
        n_v = 1.0 - self._norm(v_sc_full)

        # Fusion
        f_sc = alpha * n_b + (1.0 - alpha) * n_v
        
        # Get top k
        idx = np.argsort(f_sc)[::-1][:k]
        res = []
        for i in idx:
            res.append({
                "doc_id": self.b_ids[i],
                "bm25_score": float(b_sc[i]),
                "vec_score": float(v_sc_full[i]),
                "score": float(f_sc[i])
            })
        return res

if __name__ == "__main__":
    s = Searcher()
    print(json.dumps(s.query("test query", k=1, alpha=0.5), indent=2))
