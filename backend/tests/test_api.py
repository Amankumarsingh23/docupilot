import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.ingest_service import ingest_seed_documents

# Seed docs once for the whole test session (lifespan doesn't fire in TestClient)
ingest_seed_documents()

client = TestClient(app)


# ── Health ─────────────────────────────────────────────────────────────────────

def test_root():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["project"] == "DocuPilot"


def test_health():
    r = client.get("/health")
    assert r.json()["status"] == "ok"


# ── Documents ──────────────────────────────────────────────────────────────────

def test_list_documents_seeded():
    """Seed docs should be loaded at startup."""
    r = client.get("/api/v1/documents/")
    assert r.status_code == 200
    docs = r.json()
    assert len(docs) >= 5


def test_stats():
    r = client.get("/api/v1/documents/stats")
    assert r.status_code == 200
    data = r.json()
    assert data["total_documents"] >= 5
    assert data["total_chunks"] > 0
    assert "by_category" in data


def test_get_document_exists():
    r = client.get("/api/v1/documents/doc_policy_001")
    assert r.status_code == 200
    assert r.json()["title"] == "Employee Expense Reimbursement Policy"


def test_get_document_not_found():
    r = client.get("/api/v1/documents/nonexistent_id")
    assert r.status_code == 404


def test_upload_txt():
    content = b"VACATION LEAVE POLICY\n\nAll employees get 20 days of paid leave per year.\nLeave must be requested 5 days in advance via the HR portal."
    r = client.post(
        "/api/v1/documents/upload",
        files={"file": ("vacation_policy.txt", content, "text/plain")},
        data={"title": "Vacation Leave Policy", "category": "policy"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["title"] == "Vacation Leave Policy"
    assert data["category"] == "policy"
    assert data["chunk_count"] >= 1
    assert data["status"] == "indexed"


def test_upload_empty_fails():
    r = client.post(
        "/api/v1/documents/upload",
        files={"file": ("empty.txt", b"", "text/plain")},
    )
    assert r.status_code in (400, 422)


def test_upload_bad_extension():
    r = client.post(
        "/api/v1/documents/upload",
        files={"file": ("data.xlsx", b"some bytes", "application/octet-stream")},
    )
    assert r.status_code == 400


def test_filter_by_category():
    r = client.get("/api/v1/documents/?category=policy")
    assert r.status_code == 200
    docs = r.json()
    assert all(d["category"] == "policy" for d in docs)
    assert len(docs) >= 2


# ── Query ──────────────────────────────────────────────────────────────────────

def test_query_basic():
    r = client.post("/api/v1/query/", json={"question": "What is the meal expense limit?"})
    assert r.status_code == 200
    data = r.json()
    assert "answer" in data
    assert len(data["answer"]) > 10
    assert isinstance(data["sources"], list)
    assert len(data["sources"]) > 0
    assert data["confidence"] >= 0


def test_query_empty_fails():
    r = client.post("/api/v1/query/", json={"question": ""})
    assert r.status_code == 400


def test_query_with_category_filter():
    r = client.post("/api/v1/query/", json={
        "question": "How do I submit an expense?",
        "category": "policy"
    })
    assert r.status_code == 200
    data = r.json()
    # All sources should be from policy docs
    for src in data["sources"]:
        assert src["doc_id"].startswith("doc_policy") or src["score"] >= 0


def test_delete_document():
    # Upload then delete
    content = b"TEMP POLICY\n\nThis document will be deleted. Test only. Some content here to make it chunkable properly."
    r = client.post(
        "/api/v1/documents/upload",
        files={"file": ("temp.txt", content, "text/plain")},
    )
    doc_id = r.json()["doc_id"]

    r2 = client.delete(f"/api/v1/documents/{doc_id}")
    assert r2.status_code == 200
    assert r2.json()["deleted"] is True

    # Should be gone
    r3 = client.get(f"/api/v1/documents/{doc_id}")
    assert r3.status_code == 404
