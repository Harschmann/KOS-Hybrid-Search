import json
import random
from pathlib import Path

def make_eval():
    p = Path("data/eval")
    p.mkdir(parents=True, exist_ok=True)
    with open("data/processed/docs.jsonl", "r") as f:
        ds = [json.loads(l) for l in f]
    sm = random.sample(ds, min(25, len(ds)))
    qs, qr = [], {}
    for i, d in enumerate(sm):
        qid = f"q{i+1}"
        qt = d["title"].replace(".txt", "").replace("_", " ")
        qs.append({"qid": qid, "q": qt})
        qr[qid] = {d["doc_id"]: 1}
    with open(p / "queries.jsonl", "w") as f:
        for q in qs: f.write(json.dumps(q) + "\n")
    with open(p / "qrels.json", "w") as f:
        json.dump(qr, f, indent=2)
    print(f"Eval data saved to {p}")

if __name__ == "__main__":
    make_eval()
