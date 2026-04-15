from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api import documents, query
from app.services.ingest_service import ingest_seed_documents


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Seed documents on startup so the app is immediately usable
    count = ingest_seed_documents()
    print(f"[DocuPilot] Seeded {count} documents into vector store.")
    yield


app = FastAPI(
    title="DocuPilot API",
    description="Internal Document Q&A with RAG — by Aman Kumar Singh",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router, prefix="/api/v1")
app.include_router(query.router,     prefix="/api/v1")


@app.get("/")
def root():
    return {"project": "DocuPilot", "status": "running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
