import argparse
import json
import uuid
import re
from datetime import datetime, timezone
from pathlib import Path


def clean_text(text: str) -> str:
    """Basic whitespace cleanup: removes multiple spaces/newlines."""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def ingest_files(input_dir: str, out_file: str):
    input_path = Path(input_dir)
    output_path = Path(out_file)

    if not input_path.is_dir():
        print(f"Error: Input directory '{input_dir}' does not exist.")
        return

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f_out:
        for file_path in input_path.glob("*.txt"):
            try:
                with open(file_path, "r", encoding="utf-8") as f_in:
                    content = f_in.read()

                doc_data = {
                    "doc_id": str(uuid.uuid4()),
                    "title": file_path.name,
                    "text": clean_text(content),
                    "source": str(file_path.absolute()),
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }

                f_out.write(json.dumps(doc_data) + "\n")
                print(f"Ingested: {file_path.name}")

            except Exception as e:
                print(f"Failed to process {file_path.name}: {e}")

    print(f"Finished. Output written to {out_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Normalize .txt files into a JSONL file.")
    parser.add_argument("--input", required=True, help="Input directory containing .txt files")
    parser.add_argument("--out", required=True, help="Output JSONL file path")

    args = parser.parse_args()

    ingest_files(args.input, args.out)
