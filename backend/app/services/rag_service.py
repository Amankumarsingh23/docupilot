"""
RAG Service
Retrieval-Augmented Generation:
  1. Embed the user query
  2. Retrieve top-k relevant chunks from FAISS
  3. Build context string
  4. Call Claude API → grounded answer with inline citations
  5. Return structured QueryResponse
"""
import json
import time
from typing import Optional

import anthropic

from app.core.config import settings
from app.data.vector_store import get_store
from app.models.schemas import QueryRequest, QueryResponse, ChunkResult

_client: Optional[anthropic.Anthropic] = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    return _client


SYSTEM_PROMPT = """
You are DocuPilot, an internal knowledge assistant for a tech company.
You answer employee questions using ONLY the provided document excerpts.

Rules:
1. Answer directly and concisely — employees need quick, actionable answers
2. Cite your source at the end of each claim using [Doc: <title>]
3. If the answer spans multiple documents, cite each one
4. If the excerpts do NOT contain enough info, say: "I couldn't find this in the indexed documents. Please check with HR or your manager."
5. Never invent information not present in the excerpts
6. Format lists with bullet points when listing steps or items
7. Keep answers under 300 words unless the question genuinely requires more detail
""".strip()


def _build_context(chunks: list[ChunkResult]) -> str:
    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(
            f"[Excerpt {i} — {chunk.title} (score: {chunk.score:.2f})]\n{chunk.text}"
        )
    return "\n\n---\n\n".join(parts)


def _mock_answer(req: QueryRequest, chunks: list[ChunkResult], start: float) -> QueryResponse:
    """Rich demo response when no API key configured."""
    if not chunks:
        answer = (
            "No documents are indexed yet. Upload some documents first, "
            "or the seed documents should load automatically on startup. "
            "[Demo mode — set ANTHROPIC_API_KEY for live AI answers]"
        )
        confidence = 0.0
    else:
        top = chunks[0]
        # Build a basic answer from the top chunk
        excerpt = top.text[:300].strip()
        answer = (
            f"Based on **{top.title}**: {excerpt}… "
            f"[Doc: {top.title}]\n\n"
            f"_(Demo mode — set ANTHROPIC_API_KEY for full AI-generated answers)_"
        )
        confidence = round(float(top.score), 2)

    return QueryResponse(
        question=req.question,
        answer=answer,
        sources=chunks,
        doc_ids_used=list({c.doc_id for c in chunks}),
        confidence=confidence,
        processing_ms=int((time.time() - start) * 1000),
    )


def answer_query(req: QueryRequest) -> QueryResponse:
    """Full RAG pipeline: retrieve → generate → return."""
    start = time.time()
    store = get_store()

    # 1. Retrieve
    chunks = store.search(
        query=req.question,
        top_k=req.top_k,
        category=req.category,
    )

    # 2. Demo mode fallback
    if not settings.ANTHROPIC_API_KEY or settings.ANTHROPIC_API_KEY == "your_anthropic_api_key_here":
        return _mock_answer(req, chunks, start)

    # 3. Build prompt context
    if not chunks:
        return QueryResponse(
            question=req.question,
            answer="I couldn't find any relevant information in the indexed documents. Please upload relevant documents first.",
            sources=[],
            doc_ids_used=[],
            confidence=0.0,
            processing_ms=int((time.time() - start) * 1000),
        )

    context = _build_context(chunks)
    user_msg = f"""
Document excerpts:
{context}

---
Employee question: {req.question}

Answer based only on the excerpts above. Cite sources inline.
""".strip()

    # 4. Call Claude
    client = _get_client()
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=800,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )

    answer = message.content[0].text.strip()
    avg_score = sum(c.score for c in chunks) / len(chunks)

    return QueryResponse(
        question=req.question,
        answer=answer,
        sources=chunks,
        doc_ids_used=list({c.doc_id for c in chunks}),
        confidence=round(float(avg_score), 2),
        processing_ms=int((time.time() - start) * 1000),
    )
