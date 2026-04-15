"use client";

import { useState, useRef, useCallback } from "react";
import { Upload, Trash2, FileText, File, Loader2 } from "lucide-react";
import { api } from "@/lib/api";
import type { DocumentMeta } from "@/types";
import { cn, formatBytes, relativeTime, CATEGORY_COLORS, CATEGORY_DOT } from "@/lib/utils";

interface Props {
  docs:        DocumentMeta[];
  loading:     boolean;
  onRefresh:   () => void;
  onCategoryFilter: (cat: string | null) => void;
  activeCategory:   string | null;
}

const CATEGORIES = ["policy", "onboarding", "process", "general"];

export default function DocLibrary({
  docs, loading, onRefresh, onCategoryFilter, activeCategory,
}: Props) {
  const [uploading, setUploading]   = useState(false);
  const [deleting, setDeleting]     = useState<string | null>(null);
  const [dragging, setDragging]     = useState(false);
  const [uploadErr, setUploadErr]   = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const doUpload = useCallback(async (file: File) => {
    setUploading(true);
    setUploadErr(null);
    try {
      await api.uploadFile(file);
      onRefresh();
    } catch (e: unknown) {
      setUploadErr(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  }, [onRefresh]);

  async function handleDelete(docId: string) {
    setDeleting(docId);
    try {
      await api.deleteDoc(docId);
      onRefresh();
    } finally {
      setDeleting(null);
    }
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl flex flex-col h-full">
      {/* Header */}
      <div className="px-5 py-4 border-b border-slate-800 flex items-center justify-between">
        <h2 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
          <FileText size={14} className="text-emerald-400" />
          Document Library
        </h2>
        <button
          onClick={() => fileRef.current?.click()}
          disabled={uploading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-700 hover:bg-emerald-600 disabled:bg-slate-700 disabled:cursor-not-allowed text-white text-xs font-semibold transition-all"
        >
          {uploading
            ? <Loader2 size={11} className="animate-spin" />
            : <Upload size={11} />}
          {uploading ? "Uploading…" : "Upload"}
        </button>
        <input
          ref={fileRef}
          type="file"
          accept=".pdf,.txt"
          className="hidden"
          onChange={e => { const f = e.target.files?.[0]; if (f) doUpload(f); e.target.value = ""; }}
        />
      </div>

      {/* Category filter pills */}
      <div className="px-4 py-2.5 flex gap-2 flex-wrap border-b border-slate-800">
        <button
          onClick={() => onCategoryFilter(null)}
          className={cn(
            "text-xs px-2.5 py-1 rounded-full border transition-all",
            !activeCategory
              ? "bg-slate-700 text-slate-200 border-slate-600"
              : "text-slate-500 border-slate-800 hover:text-slate-300"
          )}
        >
          All
        </button>
        {CATEGORIES.map(cat => (
          <button
            key={cat}
            onClick={() => onCategoryFilter(cat === activeCategory ? null : cat)}
            className={cn(
              "text-xs px-2.5 py-1 rounded-full border transition-all capitalize",
              activeCategory === cat
                ? CATEGORY_COLORS[cat]
                : "text-slate-500 border-slate-800 hover:text-slate-300"
            )}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Drop zone hint */}
      <div
        onDragOver={e => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={e => {
          e.preventDefault(); setDragging(false);
          const f = e.dataTransfer.files[0];
          if (f) doUpload(f);
        }}
        className={cn(
          "mx-4 mt-3 rounded-xl border-2 border-dashed text-center py-2 text-xs transition-all",
          dragging
            ? "border-emerald-500 bg-emerald-950/30 text-emerald-400"
            : "border-slate-800 text-slate-700"
        )}
      >
        Drop PDF or .txt here
      </div>

      {uploadErr && (
        <p className="mx-4 mt-2 text-xs text-red-400 bg-red-950/40 rounded-lg px-3 py-2">
          ⚠️ {uploadErr}
        </p>
      )}

      {/* Doc list */}
      <div className="flex-1 overflow-y-auto px-4 py-3 space-y-2">
        {loading && (
          <div className="space-y-2">
            {[1,2,3,4,5].map(i => <div key={i} className="skeleton h-14" />)}
          </div>
        )}

        {!loading && docs.length === 0 && (
          <div className="flex flex-col items-center justify-center h-32 text-slate-600 text-sm">
            <File size={28} className="mb-2 text-slate-700" />
            No documents indexed yet
          </div>
        )}

        {!loading && docs.map(doc => (
          <div
            key={doc.doc_id}
            className="group flex items-start gap-3 bg-slate-800/40 hover:bg-slate-800 border border-slate-700/50 hover:border-slate-600 rounded-xl p-3 transition-all"
          >
            <div className={cn("w-2 h-2 rounded-full mt-1.5 flex-shrink-0", CATEGORY_DOT[doc.category] ?? "bg-slate-500")} />
            <div className="flex-1 min-w-0">
              <p className="text-xs font-medium text-slate-200 truncate leading-snug">{doc.title}</p>
              <div className="flex items-center gap-2 mt-1 flex-wrap">
                <span className={cn("text-xs px-1.5 py-0.5 rounded border capitalize", CATEGORY_COLORS[doc.category])}>
                  {doc.category}
                </span>
                <span className="text-xs text-slate-600">{doc.chunk_count} chunks</span>
                <span className="text-xs text-slate-600">{formatBytes(doc.size_bytes)}</span>
                <span className="text-xs text-slate-700">{relativeTime(doc.uploaded_at)}</span>
              </div>
            </div>
            <button
              onClick={() => handleDelete(doc.doc_id)}
              disabled={deleting === doc.doc_id}
              className="opacity-0 group-hover:opacity-100 p-1 rounded-lg text-slate-600 hover:text-red-400 hover:bg-red-950/40 transition-all flex-shrink-0"
            >
              {deleting === doc.doc_id
                ? <Loader2 size={13} className="animate-spin" />
                : <Trash2 size={13} />}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
