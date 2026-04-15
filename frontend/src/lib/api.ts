import type {
  DocumentMeta, QueryRequest, QueryResponse,
  VectorStats, DeleteResponse,
} from "@/types";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, init);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  // Documents
  listDocs: (category?: string) =>
    apiFetch<DocumentMeta[]>(
      `/api/v1/documents/${category ? `?category=${category}` : ""}`
    ),

  getStats: () =>
    apiFetch<VectorStats>("/api/v1/documents/stats"),

  uploadFile: (file: File, title?: string, category?: string) => {
    const form = new FormData();
    form.append("file", file);
    if (title)    form.append("title", title);
    if (category) form.append("category", category);
    return apiFetch<DocumentMeta>("/api/v1/documents/upload", {
      method: "POST",
      body: form,
    });
  },

  deleteDoc: (docId: string) =>
    apiFetch<DeleteResponse>(`/api/v1/documents/${docId}`, { method: "DELETE" }),

  // Query
  query: (req: QueryRequest) =>
    apiFetch<QueryResponse>("/api/v1/query/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req),
    }),
};
