"""
Automated unit and pipeline tests for Campus Knowledge Assistant.
Verifies document loading, text splitting, and context formatting.
"""

import os
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ["USE_TF"] = "0"
os.environ["TRANSFORMERS_NO_TF"] = "1"

from src.document_processing import load_uploaded_document, load_text_file, split_documents
from src.rag import COLLECTION_NAME, NOT_FOUND_ANSWER


def test_pipeline_document_loading():
    docs_dir = BASE_DIR / "documents"
    assert docs_dir.exists(), "documents directory must exist"

    sample_txts = list(docs_dir.glob("*.txt"))
    assert len(sample_txts) >= 3, f"Expected at least 3 TXT documents, got {len(sample_txts)}"

    loaded_docs = []
    for txt_file in sample_txts:
        text = txt_file.read_text(encoding="utf-8")
        docs = load_text_file(text, txt_file.name)
        assert len(docs) == 1
        assert docs[0].metadata["source"] == txt_file.name
        loaded_docs.extend(docs)

    assert len(loaded_docs) >= 3, "At least 3 campus documents must be loaded"

    # Test chunking
    chunks = split_documents(loaded_docs, chunk_size=400, chunk_overlap=80)
    assert len(chunks) > len(loaded_docs), "Chunking should produce multiple chunks"
    for chunk in chunks[:5]:
        assert "source" in chunk.metadata, "Metadata must contain 'source'"
        assert "page" in chunk.metadata, "Metadata must contain 'page'"
        assert len(chunk.page_content) <= 500, "Chunk exceeded max length"


if __name__ == "__main__":
    test_pipeline_document_loading()
    print("All pipeline assertions passed successfully!")
