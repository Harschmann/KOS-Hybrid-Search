import argparse
from backend.app.index_bm25 import build_bm25
from backend.app.index_vector import build_vector

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Main indexing script")
    p.add_argument("--input", default="data/processed/docs.jsonl", help="Input JSONL")
    args = p.parse_args()

    in_f = args.input
    
    print(f"--- Starting BM25 indexing from {in_f} ---")
    build_bm25(in_f, "data/index/bm25")
    print("--- BM25 indexing complete ---\n")

    print(f"--- Starting Vector indexing from {in_f} ---")
    build_vector(in_f, "data/index/vector")
    print("--- Vector indexing complete ---")
