# DocuPilot — Internal Document Q&A with RAG

> **Internship project for Plaid Inc. (2026 Summer)**  
> Built by [Aman Kumar Singh](https://github.com/Amankumarsingh23) · IIT Kanpur

DocuPilot eliminates the time employees waste searching through policy PDFs, onboarding guides, and process manuals. Ask a question in plain English — get a grounded answer with cited sources, powered by FAISS vector search + Claude AI.

---

## Features

| Feature | Detail |
|---|---|
| **RAG Pipeline** | PDF/TXT ingestion → chunking → FAISS embeddings → Claude answer |
| **Source Citations** | Every answer cites the exact document chunks used |
| **Document Library** | Upload, browse, filter by category, delete |
| **Category Filtering** | Policy · Onboarding · Process · General |
| **Seed Documents** | 5 realistic internal docs loaded on startup (no upload needed) |
| **Demo Mode** | Full UI works without an API key |
| **GCP Ready** | Docker + Cloud Run deployment guide included |

---

## Architecture

```
User Question
     │
     ▼
FAISS Vector Search  ←── Indexed Chunks (PDF/TXT)
     │
     ▼ top-k chunks
Claude API (RAG prompt)
     │
     ▼
Grounded Answer + Citations
```

**Stack:** Python 3.12 · FastAPI · FAISS · pypdf · Next.js 14 · TypeScript · Tailwind CSS · Docker · GCP Cloud Run

---

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add ANTHROPIC_API_KEY (optional)
uvicorn app.main:app --reload --port 8000
# 5 seed documents are indexed automatically on startup
```

### Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev                    # → http://localhost:3000
```

### Docker (both at once)

```bash
cp backend/.env.example backend/.env
docker-compose up --build
```

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/documents/upload` | Upload PDF or .txt file |
| `GET`  | `/api/v1/documents/` | List documents (filter: `?category=policy`) |
| `GET`  | `/api/v1/documents/stats` | Vector store stats |
| `GET`  | `/api/v1/documents/{id}` | Get document metadata |
| `DELETE` | `/api/v1/documents/{id}` | Remove document from index |
| `POST` | `/api/v1/query/` | **RAG query → answer + sources** |

**Query example:**
```bash
curl -X POST http://localhost:8000/api/v1/query/ \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the meal expense limit?", "category": "policy"}'
```

**Response:**
```json
{
  "answer": "The meal expense limit is ¥3,000 per meal for solo dining and ¥5,000 per person for client entertainment. [Doc: Employee Expense Reimbursement Policy]",
  "sources": [
    {
      "doc_id": "doc_policy_001",
      "title": "Employee Expense Reimbursement Policy",
      "chunk_id": 2,
      "text": "Meals: Up to ¥3,000 per meal for solo dining...",
      "score": 0.87
    }
  ],
  "confidence": 0.87,
  "processing_ms": 623
}
```

---

## Seed Documents

Loaded automatically on startup — no uploads needed to demo:

| Document | Category |
|---|---|
| Employee Expense Reimbursement Policy | policy |
| New Employee Onboarding Guide | onboarding |
| Production Deployment Process | process |
| Remote Work & Hybrid Policy | policy |
| Code Review Guidelines | process |

---

## Tests

```bash
cd backend && pytest tests/ -v
# 14/14 passing
```

---

## Production (GCP)

```bash
# Backend → Cloud Run
gcloud builds submit ./backend --tag gcr.io/PROJECT/docupilot-backend
gcloud run deploy docupilot-backend \
  --image gcr.io/PROJECT/docupilot-backend \
  --region asia-northeast1 \
  --set-env-vars ANTHROPIC_API_KEY=sk-...

# Frontend → Vercel
cd frontend && npx vercel --prod
```

In production, replace hash-based embeddings in `vector_store.py` with `voyage-3` or `text-embedding-3-small` for significantly higher retrieval accuracy.

---

## Author

**Aman Kumar Singh** · IIT Kanpur  
[GitHub](https://github.com/Amankumarsingh23) · [LinkedIn](https://linkedin.com/in/aman-singh-iitkanpur)

*Built for Plaid Inc. 2026 Summer Corporate Engineer internship application.*
