"""
Vector Store — FAISS-based RAG Engine
Pipeline:
  text → chunk → embed (TF-IDF hash vectors) → FAISS index
  query → embed → FAISS search → top-k chunks

Uses lightweight hash-based embeddings (no external embedding API needed).
In production, swap _embed() for OpenAI/Vertex AI text-embedding-3 calls.
"""

import hashlib
import math
import re
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

import numpy as np
import faiss

from app.core.config import settings
from app.models.schemas import DocumentMeta, ChunkResult, DocStatus

# ── Embedding dimension (must be fixed) ────────────────────────────────────────
EMBED_DIM = 256


def _tokenize(text: str) -> List[str]:
    """Simple whitespace + punctuation tokenizer."""
    return re.findall(r"[a-zA-Z0-9]+", text.lower())


def _embed(text: str) -> np.ndarray:
    """
    Lightweight deterministic embedding using character n-gram hashing.
    Produces a normalised EMBED_DIM float32 vector.

    Production replacement:
        from anthropic import Anthropic
        # Use voyage-3 or text-embedding-3-small
    """
    tokens = _tokenize(text)
    vec = np.zeros(EMBED_DIM, dtype=np.float32)

    for token in tokens:
        # 1-gram hash
        h = int(hashlib.md5(token.encode()).hexdigest(), 16) % EMBED_DIM
        vec[h] += 1.0
        # 2-gram: consecutive token pairs
    for a, b in zip(tokens, tokens[1:]):
        h = int(hashlib.md5(f"{a}{b}".encode()).hexdigest(), 16) % EMBED_DIM
        vec[h] += 0.5

    # L2-normalise
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec /= norm
    return vec


def _chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]:
    """Split text into overlapping character chunks on word boundaries."""
    words = text.split()
    chunks: List[str] = []
    current: List[str] = []
    current_len = 0

    for word in words:
        current.append(word)
        current_len += len(word) + 1
        if current_len >= chunk_size:
            chunks.append(" ".join(current))
            # keep overlap words
            overlap_words = []
            overlap_len = 0
            for w in reversed(current):
                if overlap_len + len(w) > overlap:
                    break
                overlap_words.insert(0, w)
                overlap_len += len(w) + 1
            current = overlap_words
            current_len = overlap_len

    if current:
        chunks.append(" ".join(current))

    return [c for c in chunks if len(c.strip()) > 20]


# ── In-memory stores ────────────────────────────────────────────────────────────

class VectorStore:
    def __init__(self):
        self.index = faiss.IndexFlatIP(EMBED_DIM)   # inner product = cosine on normalised vecs
        self.chunks: List[dict] = []                 # {doc_id, filename, title, chunk_id, text}
        self.docs:   Dict[str, DocumentMeta] = {}

    # ── Indexing ──────────────────────────────────────────────────────────────

    def add_document(
        self,
        doc_id:    str,
        filename:  str,
        title:     str,
        category:  str,
        text:      str,
        size_bytes: int = 0,
        page_count: int = 1,
    ) -> DocumentMeta:
        chunks = _chunk_text(text, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
        if not chunks:
            raise ValueError("Document produced no indexable chunks after chunking.")

        vectors = np.stack([_embed(c) for c in chunks]).astype(np.float32)
        base_idx = len(self.chunks)

        for i, chunk_text in enumerate(chunks):
            self.chunks.append({
                "doc_id":   doc_id,
                "filename": filename,
                "title":    title,
                "chunk_id": i,
                "text":     chunk_text,
                "faiss_idx": base_idx + i,
            })

        self.index.add(vectors)

        meta = DocumentMeta(
            doc_id=doc_id,
            filename=filename,
            title=title,
            category=category,
            page_count=page_count,
            chunk_count=len(chunks),
            size_bytes=size_bytes,
            status=DocStatus.indexed,
            uploaded_at=datetime.now(timezone.utc).isoformat(),
        )
        self.docs[doc_id] = meta
        return meta

    # ── Search ────────────────────────────────────────────────────────────────

    def search(
        self,
        query:    str,
        top_k:    int = 4,
        category: Optional[str] = None,
    ) -> List[ChunkResult]:
        if self.index.ntotal == 0:
            return []

        q_vec = _embed(query).reshape(1, -1).astype(np.float32)
        k = min(top_k * 4, self.index.ntotal)   # over-fetch then filter
        scores, indices = self.index.search(q_vec, k)

        results: List[ChunkResult] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.chunks):
                continue
            chunk = self.chunks[idx]
            doc_meta = self.docs.get(chunk["doc_id"])

            # Category filter
            if category and doc_meta and doc_meta.category != category:
                continue

            results.append(ChunkResult(
                doc_id=chunk["doc_id"],
                filename=chunk["filename"],
                title=chunk["title"],
                chunk_id=chunk["chunk_id"],
                text=chunk["text"],
                score=float(max(0.0, score)),
            ))
            if len(results) >= top_k:
                break

        return results

    # ── Delete ────────────────────────────────────────────────────────────────

    def delete_document(self, doc_id: str) -> bool:
        if doc_id not in self.docs:
            return False

        # Remove chunks and rebuild index
        self.chunks = [c for c in self.chunks if c["doc_id"] != doc_id]
        del self.docs[doc_id]

        # Rebuild FAISS index from remaining chunks
        self.index = faiss.IndexFlatIP(EMBED_DIM)
        if self.chunks:
            vectors = np.stack([_embed(c["text"]) for c in self.chunks]).astype(np.float32)
            self.index.add(vectors)
            for i, chunk in enumerate(self.chunks):
                chunk["faiss_idx"] = i

        return True

    # ── Accessors ─────────────────────────────────────────────────────────────

    def list_docs(self) -> List[DocumentMeta]:
        return sorted(self.docs.values(), key=lambda d: d.uploaded_at, reverse=True)

    def get_doc(self, doc_id: str) -> Optional[DocumentMeta]:
        return self.docs.get(doc_id)

    def stats(self) -> dict:
        categories: Dict[str, int] = {}
        for d in self.docs.values():
            categories[d.category] = categories.get(d.category, 0) + 1
        return {
            "total_documents": len(self.docs),
            "total_chunks":    len(self.chunks),
            "index_vectors":   self.index.ntotal,
            "by_category":     categories,
        }


# Singleton instance shared across the app
_store = VectorStore()


def get_store() -> VectorStore:
    return _store
