import json
import pickle
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from rank_bm25 import BM25Okapi


def tokenize(text: str):
    """Simple tokenization: lowercase and split by whitespace."""
    return text.lower().split()


def build_bm25(in_path: str, out_dir: str):
    input_path = Path(in_path)
    output_dir = Path(out_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    corpus = []
    doc_ids = []
    
    # Read JSONL and prepare corpus
    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            # Combine title and text for indexing
            combined_text = f"{data['title']} {data['text']}"
            corpus.append(tokenize(combined_text))
            doc_ids.append(data["doc_id"])

    # Build BM25 index
    bm25 = BM25Okapi(corpus)

    # Save the index and doc_ids
    index_data = {
        "bm25": bm25,
        "doc_ids": doc_ids
    }
    
    index_path = output_dir / "index.pkl"
    with open(index_path, "wb") as f:
        pickle.dump(index_data, f)

    # Calculate corpus hash (using the input file's content)
    with open(input_path, "rb") as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()

    # Save metadata
    metadata = {
        "corpus_hash": file_hash,
        "build_timestamp": datetime.now(timezone.utc).isoformat(),
        "num_docs": len(doc_ids)
    }
    
    metadata_path = output_dir / "metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4)

    print(f"BM25 index built and saved to {index_path}")
    print(f"Metadata saved to {metadata_path}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Build BM25 index from JSONL docs.")
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--out-dir", required=True, help="Output directory for index and metadata")
    
    args = parser.parse_args()
    build_bm25(args.input, args.out_dir)
