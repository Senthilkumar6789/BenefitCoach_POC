"""
Document ingestion service.
Uses Unstructured.io + PyMuPDF to extract text from uploaded files,
then indexes the content into the knowledge base.
"""
import logging
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)


def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    """
    Extract plain text from an uploaded file.
    Supports PDF (via PyMuPDF) and other formats (via Unstructured).
    """
    suffix = Path(filename).suffix.lower()

    if suffix == ".pdf":
        return _extract_pdf(file_bytes)
    else:
        return _extract_unstructured(file_bytes, filename)


def _extract_pdf(file_bytes: bytes) -> str:
    try:
        import fitz  # PyMuPDF
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            return "\n".join(page.get_text() for page in doc)
    except Exception as e:
        logger.error("PDF extraction failed: %s", e)
        return ""


def _extract_unstructured(file_bytes: bytes, filename: str) -> str:
    try:
        from unstructured.partition.auto import partition
        with tempfile.NamedTemporaryFile(suffix=Path(filename).suffix, delete=False) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name
        elements = partition(filename=tmp_path)
        return "\n".join(str(el) for el in elements)
    except Exception as e:
        logger.error("Unstructured extraction failed: %s", e)
        return ""
