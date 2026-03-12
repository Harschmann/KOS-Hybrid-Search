import json
import hashlib
import hnswlib
import numpy as np
from datetime import datetime, timezone
from pathlib import Path
from sentence_transformers import SentenceTransformer


def build_vector(in_path: str, out_dir: str):
    input_path = Path(in_path)
    output_dir = Path(out_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    model_name = "all-MiniLM-L6-v2"
    print(f"Loading model: {model_name}")
    model = SentenceTransformer(model_name, device="cpu")

    texts = []
    doc_ids = []
    
    # Read JSONL and extract text
    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            # Use combined title and text for vector embedding
            combined_text = f"{data['title']} {data['text']}"
            texts.append(combined_text)
            doc_ids.append(data["doc_id"])

    if not texts:
        print("No documents found for indexing.")
        return

    # Generate embeddings
    print(f"Generating embeddings for {len(texts)} documents...")
    embeddings = model.encode(texts, convert_to_numpy=True)
    dimension = embeddings.shape[1]

    # Build HNSW index
    print(f"Building HNSW index (dimension={dimension})...")
    # L2 is squared L2 distance (similar to IndexFlatL2 in FAISS)
    p = hnswlib.Index(space='l2', dim=dimension)
    
    # Initializing index
    # max_elements: maximum number of elements in the index
    # ef_construction: controls the trade-off between index quality and construction time
    # M: maximum number of outgoing connections in the graph
    num_elements = len(embeddings)
    p.init_index(max_elements=num_elements, ef_construction=200, M=16)
    
    # Adding data to index
    p.add_items(embeddings, np.arange(num_elements))
    
    # Controlling the recall by setting ef:
    p.set_ef(50) # ef should always be > k

    # Save the index
    index_path = output_dir / "index.bin"
    p.save_index(str(index_path))

    # Save mapping of index to doc_ids
    ids_path = output_dir / "doc_ids.json"
    with open(ids_path, "w", encoding="utf-8") as f:
        json.dump(doc_ids, f)

    # Calculate corpus hash
    with open(input_path, "rb") as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()

    # Save metadata
    metadata = {
        "model_name": model_name,
        "dimension": dimension,
        "corpus_hash": file_hash,
        "build_timestamp": datetime.now(timezone.utc).isoformat(),
        "num_docs": len(doc_ids)
    }
    
    metadata_path = output_dir / "metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4)

    print(f"Vector index built and saved to {index_path}")
    print(f"Metadata saved to {metadata_path}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Build HNSW vector index from JSONL docs.")
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--out-dir", required=True, help="Output directory for index and metadata")
    
    args = parser.parse_args()
    build_vector(args.input, args.out_dir)
