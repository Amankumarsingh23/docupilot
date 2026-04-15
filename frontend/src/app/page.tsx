"use client";

import { useCallback, useEffect, useState } from "react";
import { BookMarked, RefreshCw } from "lucide-react";
import { api } from "@/lib/api";
import type { DocumentMeta, VectorStats } from "@/types";
import { cn } from "@/lib/utils";

import StatsBar   from "@/components/ui/StatsBar";
import DocLibrary from "@/components/docs/DocLibrary";
import ChatPanel  from "@/components/chat/ChatPanel";

export default function Home() {
  const [docs, setDocs]               = useState<DocumentMeta[]>([]);
  const [stats, setStats]             = useState<VectorStats | null>(null);
  const [loading, setLoading]         = useState(true);
  const [refreshing, setRefreshing]   = useState(false);
  const [categoryFilter, setCategoryFilter] = useState<string | null>(null);

  const fetchAll = useCallback(async (cat?: string | null) => {
    try {
      const [d, s] = await Promise.all([
        api.listDocs(cat ?? undefined),
        api.getStats(),
      ]);
      setDocs(d);
      setStats(s);
    } catch (e) {
      console.error("Fetch failed:", e);
    }
  }, []);

  useEffect(() => {
    fetchAll(categoryFilter).finally(() => setLoading(false));
  }, [fetchAll, categoryFilter]);

  async function handleRefresh() {
    setRefreshing(true);
    await fetchAll(categoryFilter);
    setRefreshing(false);
  }

  function handleCategoryFilter(cat: string | null) {
    setCategoryFilter(cat);
  }

  return (
    <div className="min-h-screen bg-slate-950">
      {/* Topbar */}
      <header className="border-b border-slate-800 bg-slate-950/80 backdrop-blur sticky top-0 z-20">
        <div className="max-w-screen-xl mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-7 h-7 rounded-lg bg-emerald-700 flex items-center justify-center">
              <BookMarked size={14} className="text-white" />
            </div>
            <span className="font-semibold text-slate-100 text-sm">DocuPilot</span>
            <span className="text-xs text-slate-600 border-l border-slate-800 pl-3 hidden sm:block">
              Internal Document Q&amp;A · RAG + Claude AI
            </span>
          </div>
          <button
            onClick={handleRefresh}
            className="flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-300 transition-colors"
          >
            <RefreshCw size={13} className={cn(refreshing && "animate-spin")} />
            <span className="hidden sm:block">Refresh</span>
          </button>
        </div>
      </header>

      <main className="max-w-screen-xl mx-auto px-4 sm:px-6 py-6 space-y-6">
        {/* Stats row */}
        <StatsBar stats={stats} loading={loading} />

        {/* Main 2-column layout */}
        <div className="grid grid-cols-1 lg:grid-cols-[320px_1fr] gap-5" style={{ minHeight: "70vh" }}>
          {/* Left: Document library */}
          <DocLibrary
            docs={docs}
            loading={loading}
            onRefresh={() => fetchAll(categoryFilter)}
            onCategoryFilter={handleCategoryFilter}
            activeCategory={categoryFilter}
          />

          {/* Right: Chat */}
          <ChatPanel categoryFilter={categoryFilter} />
        </div>
      </main>

      <footer className="text-center text-xs text-slate-800 py-5">
        DocuPilot · Aman Kumar Singh · IIT Kanpur · github.com/Amankumarsingh23
      </footer>
    </div>
  );
}
