"""
Ingest Service
Handles PDF and plain-text file ingestion → chunking → vector store indexing.
"""
import uuid
import re
from typing import Tuple

from pypdf import PdfReader

from app.data.vector_store import get_store
from app.models.schemas import DocumentMeta


def _extract_text_from_pdf(content: bytes) -> Tuple[str, int]:
    """Extract text from PDF bytes. Returns (text, page_count)."""
    import io
    reader = PdfReader(io.BytesIO(content))
    pages = []
    for page in reader.pages:
        t = page.extract_text()
        if t:
            pages.append(t.strip())
    return "\n\n".join(pages), len(reader.pages)


def _extract_text_from_txt(content: bytes) -> Tuple[str, int]:
    """Decode plain text. Returns (text, estimated_page_count)."""
    text = content.decode("utf-8", errors="replace")
    # Rough page estimate: 3000 chars ≈ 1 page
    pages = max(1, len(text) // 3000)
    return text, pages


def _infer_category(filename: str, text: str) -> str:
    """Guess document category from filename + first 500 chars."""
    hint = (filename + " " + text[:500]).lower()
    if any(k in hint for k in ["policy", "reimburs", "rule", "guideline", "remote", "leave"]):
        return "policy"
    if any(k in hint for k in ["onboard", "welcome", "new employee", "first day", "setup"]):
        return "onboarding"
    if any(k in hint for k in ["process", "deploy", "procedure", "step", "checklist", "review"]):
        return "process"
    return "general"


def _infer_title(filename: str, text: str) -> str:
    """Try to extract a title from first line, else clean filename."""
    first_line = text.strip().split("\n")[0].strip()
    # Use first line if it looks title-like (not too long, no special chars)
    if 5 < len(first_line) < 100 and first_line.isupper() or first_line.istitle():
        return first_line.title()
    # Fall back to filename without extension
    return re.sub(r"[_\-]", " ", filename.rsplit(".", 1)[0]).title()


def ingest_file(
    content: bytes,
    filename: str,
    title: str | None = None,
    category: str | None = None,
) -> DocumentMeta:
    """Parse file bytes, chunk text, add to vector store. Returns DocumentMeta."""
    ext = filename.rsplit(".", 1)[-1].lower()

    if ext == "pdf":
        text, page_count = _extract_text_from_pdf(content)
    else:
        text, page_count = _extract_text_from_txt(content)

    if not text.strip():
        raise ValueError("No extractable text found in the uploaded file.")

    doc_id   = f"doc_{uuid.uuid4().hex[:8]}"
    resolved_title    = title or _infer_title(filename, text)
    resolved_category = category or _infer_category(filename, text)

    store = get_store()
    meta  = store.add_document(
        doc_id=doc_id,
        filename=filename,
        title=resolved_title,
        category=resolved_category,
        text=text,
        size_bytes=len(content),
        page_count=page_count,
    )
    return meta


def ingest_seed_documents() -> int:
    """Load built-in seed documents into vector store. Returns count added."""
    from app.data.mock_docs import get_all_seed_docs
    store = get_store()
    count = 0
    for doc in get_all_seed_docs():
        if doc["doc_id"] not in store.docs:
            store.add_document(
                doc_id=doc["doc_id"],
                filename=doc["filename"],
                title=doc["title"],
                category=doc["category"],
                text=doc["content"],
                size_bytes=len(doc["content"].encode()),
                page_count=1,
            )
            count += 1
    return count
