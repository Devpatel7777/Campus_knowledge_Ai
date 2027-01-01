"""Document loading and chunking utilities for PDF and TXT inputs."""
from __future__ import annotations

import io
from pathlib import Path
from typing import Iterable

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

MAX_FILE_BYTES = 10 * 1024 * 1024
SUPPORTED_EXTENSIONS = {".pdf", ".txt"}


def _validate_file(file_name: str, content: bytes) -> str:
    suffix = Path(file_name).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError("Only PDF and TXT files are supported.")
    if len(content) > MAX_FILE_BYTES:
        raise ValueError("File exceeds the 10 MB per-file limit.")
    if not content:
        raise ValueError("File is empty.")
    return suffix


def load_text_file(text: str, file_name: str) -> list[Document]:
    """Convert TXT content to one LangChain Document."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("No readable text was found in this TXT file.")
    return [Document(page_content=cleaned, metadata={"source": Path(file_name).name, "page": 1, "file_type": "txt"})]


def load_uploaded_document(file_name: str, content: bytes) -> list[Document]:
    """Extract text from an uploaded PDF/TXT file without trusting its filename as a path."""
    suffix = _validate_file(file_name, content)
    safe_name = Path(file_name).name

    if suffix == ".txt":
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = content.decode("cp1252", errors="replace")
        return load_text_file(text, safe_name)

    try:
        reader = PdfReader(io.BytesIO(content), strict=False)
    except Exception as exc:
        raise ValueError(f"Could not read PDF: {exc}") from exc

    documents: list[Document] = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            documents.append(Document(
                page_content=text,
                metadata={"source": safe_name, "page": page_number, "file_type": "pdf"},
            ))
    if not documents:
        raise ValueError("No selectable text was found. Scanned/image-only PDFs need OCR, which this beginner version does not include.")
    return documents


def split_documents(
    documents: Iterable[Document],
    chunk_size: int = 900,
    chunk_overlap: int = 150,
) -> list[Document]:
    """Split text while preserving source/page metadata and recording chunk offsets."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be non-negative and smaller than chunk_size.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(list(documents))
