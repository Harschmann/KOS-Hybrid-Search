import json
import pytest
import uuid
from pathlib import Path
from backend.app.ingest import ingest_files


@pytest.fixture
def mock_input_dir(tmp_path):
    """Fixture to create a temporary directory with two mock .txt files."""
    input_dir = tmp_path / "raw"
    input_dir.mkdir()
    
    file1 = input_dir / "doc1.txt"
    file1.write_text("This is the first mock file content.", encoding="utf-8")
    
    file2 = input_dir / "doc2.txt"
    file2.write_text("Second file content\nwith multiple\n\nnewlines.", encoding="utf-8")
    
    return input_dir


def test_ingest_files(mock_input_dir, tmp_path):
    """Tests the ingestion logic by verifying the output JSONL file."""
    output_file = tmp_path / "processed" / "docs.jsonl"
    
    # Run the ingestion logic
    ingest_files(str(mock_input_dir), str(output_file))
    
    # Verify the output file exists
    assert output_file.exists()
    
    # Read the JSONL file lines
    with open(output_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    # Verify it contains exactly two lines
    assert len(lines) == 2
    
    # Verify the contents of each line
    titles = set()
    texts = set()
    for line in lines:
        data = json.loads(line)
        
        # Check doc_id is a valid UUID
        assert uuid.UUID(data["doc_id"])
        
        # Check title and text
        titles.add(data["title"])
        texts.add(data["text"])
        
        # Check created_at exists and source exists
        assert "created_at" in data
        assert "source" in data

    assert "doc1.txt" in titles
    assert "doc2.txt" in titles
    assert "This is the first mock file content." in texts
    assert "Second file content with multiple newlines." in texts  # Check whitespace cleanup
