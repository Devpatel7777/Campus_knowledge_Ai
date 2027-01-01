import os
os.environ["USE_TF"] = "0"
os.environ["TRANSFORMERS_NO_TF"] = "1"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

from pathlib import Path
import pytest
from langchain_core.documents import Document
from src.document_processing import load_text_file, load_uploaded_document, split_documents


def test_load_text_upload_preserves_source_metadata():
    docs = load_uploaded_document("attendance_rules.txt", b"Attendance must be at least 75 percent.")
    assert len(docs) == 1
    assert docs[0].metadata["source"] == "attendance_rules.txt"
    assert docs[0].metadata["page"] == 1
    assert "75 percent" in docs[0].page_content


def test_rejects_unsupported_file_type():
    with pytest.raises(ValueError, match="Only PDF and TXT"):
        load_uploaded_document("notes.docx", b"sample")


def test_rejects_empty_text():
    with pytest.raises(ValueError, match="No readable text"):
        load_text_file("  ", "empty.txt")


def test_chunking_preserves_metadata_and_splits_long_text():
    doc = Document(
        page_content=("Campus attendance policy. " * 100),
        metadata={"source": "policy.txt", "page": 1},
    )
    chunks = split_documents([doc], chunk_size=300, chunk_overlap=50)
    assert len(chunks) > 1
    assert all(chunk.metadata["source"] == "policy.txt" for chunk in chunks)
    assert all("start_index" in chunk.metadata for chunk in chunks)


def test_chunk_overlap_must_be_smaller_than_chunk_size():
    with pytest.raises(ValueError, match="smaller than chunk_size"):
        split_documents([Document(page_content="abc", metadata={})], chunk_size=100, chunk_overlap=100)
