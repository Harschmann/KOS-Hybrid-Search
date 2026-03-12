import json
import uuid
import random
from pathlib import Path

def make_eval(out_d: str):
    d = Path(out_d)
    d.mkdir(parents=True, exist_ok=True)
    
    qs = []
    qrels = {}
    
    # Mock doc_ids (we only have one from our previous test, but we'll generate some dummy ones)
    # To make it realistic, let's use the one we know exists and some others
    known_id = "5c70136f-8f89-4fb5-a249-df02fb685e6c"
    
    for i in range(25):
        qid = f"q{i+1}"
        q_txt = f"dummy query number {i+1}"
        qs.append({"qid": qid, "q": q_txt})
        
        # 3 to 5 dummy doc_ids
        n = random.randint(3, 5)
        rels = {str(uuid.uuid4()): 1 for _ in range(n-1)}
        rels[known_id] = 1 # Include the one we know
        qrels[qid] = rels

    with open(d / "queries.jsonl", "w") as f:
        for q in qs:
            f.write(json.dumps(q) + "\n")
            
    with open(d / "qrels.json", "w") as f:
        json.dump(qrels, f, indent=2)

    print(f"Eval data generated in {out_d}")

if __name__ == "__main__":
    make_eval("data/eval")
