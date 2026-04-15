export type DocCategory = "policy" | "onboarding" | "process" | "general";
export type DocStatus   = "indexed" | "pending" | "failed";

export interface DocumentMeta {
  doc_id:      string;
  filename:    string;
  title:       string;
  category:    DocCategory;
  page_count:  number;
  chunk_count: number;
  size_bytes:  number;
  status:      DocStatus;
  uploaded_at: string;
}

export interface ChunkResult {
  doc_id:   string;
  filename: string;
  title:    string;
  chunk_id: number;
  text:     string;
  score:    number;
}

export interface QueryRequest {
  question: string;
  top_k?:   number;
  category?: string;
}

export interface QueryResponse {
  question:      string;
  answer:        string;
  sources:       ChunkResult[];
  doc_ids_used:  string[];
  confidence:    number;
  processing_ms: number;
}

export interface VectorStats {
  total_documents: number;
  total_chunks:    number;
  index_vectors:   number;
  by_category:     Record<string, number>;
}

export interface DeleteResponse {
  doc_id:  string;
  deleted: boolean;
  message: string;
}
