from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class DocStatus(str, Enum):
    indexed   = "indexed"
    pending   = "pending"
    failed    = "failed"


class DocumentMeta(BaseModel):
    doc_id:      str
    filename:    str
    title:       str
    category:    str          # policy | onboarding | process | general
    page_count:  int
    chunk_count: int
    size_bytes:  int
    status:      DocStatus
    uploaded_at: str


class ChunkResult(BaseModel):
    doc_id:   str
    filename: str
    title:    str
    chunk_id: int
    text:     str
    score:    float           # cosine similarity 0-1


class QueryRequest(BaseModel):
    question: str
    top_k:    int  = 4
    category: Optional[str] = None   # filter by category


class QueryResponse(BaseModel):
    question:     str
    answer:       str
    sources:      List[ChunkResult]
    doc_ids_used: List[str]
    confidence:   float
    processing_ms: int


class DeleteResponse(BaseModel):
    doc_id:  str
    deleted: bool
    message: str
