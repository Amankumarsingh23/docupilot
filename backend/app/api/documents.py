from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional, List

from app.models.schemas import DocumentMeta, DeleteResponse
from app.services.ingest_service import ingest_file
from app.data.vector_store import get_store

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {"pdf", "txt"}
MAX_BYTES = 20 * 1024 * 1024  # 20 MB


@router.post("/upload", response_model=DocumentMeta)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
):
    """Upload a PDF or .txt file and index it into the RAG pipeline."""
    if not file.filename:
        raise HTTPException(400, "No file provided")

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Unsupported file type '.{ext}'. Allowed: {ALLOWED_EXTENSIONS}")

    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(413, f"File too large. Maximum size: 20 MB")
    if not content:
        raise HTTPException(400, "Uploaded file is empty")

    try:
        meta = ingest_file(
            content=content,
            filename=file.filename,
            title=title,
            category=category,
        )
    except ValueError as e:
        raise HTTPException(422, str(e))

    return meta


@router.get("/", response_model=List[DocumentMeta])
def list_documents(category: Optional[str] = None):
    """List all indexed documents, optionally filtered by category."""
    store = get_store()
    docs = store.list_docs()
    if category:
        docs = [d for d in docs if d.category == category]
    return docs


@router.get("/stats")
def get_stats():
    """Return vector store statistics."""
    return get_store().stats()


@router.get("/{doc_id}", response_model=DocumentMeta)
def get_document(doc_id: str):
    """Get metadata for a single document."""
    store = get_store()
    doc = store.get_doc(doc_id)
    if not doc:
        raise HTTPException(404, f"Document '{doc_id}' not found")
    return doc


@router.delete("/{doc_id}", response_model=DeleteResponse)
def delete_document(doc_id: str):
    """Remove a document and its chunks from the index."""
    store = get_store()
    if not store.get_doc(doc_id):
        raise HTTPException(404, f"Document '{doc_id}' not found")
    ok = store.delete_document(doc_id)
    return DeleteResponse(
        doc_id=doc_id,
        deleted=ok,
        message="Document removed from index" if ok else "Delete failed",
    )
