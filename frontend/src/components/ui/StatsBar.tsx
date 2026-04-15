"use client";

import { Database, FileText, Layers, Tag } from "lucide-react";
import type { VectorStats } from "@/types";

interface Props {
  stats: VectorStats | null;
  loading?: boolean;
}

export default function StatsBar({ stats, loading }: Props) {
  const items = [
    { icon: FileText, label: "Documents", value: stats?.total_documents ?? 0 },
    { icon: Layers,   label: "Chunks",    value: stats?.total_chunks ?? 0 },
    { icon: Database, label: "Vectors",   value: stats?.index_vectors ?? 0 },
    {
      icon: Tag, label: "Categories",
      value: stats ? Object.keys(stats.by_category).length : 0,
    },
  ];

  if (loading) {
    return (
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {[1,2,3,4].map(i => <div key={i} className="skeleton h-16" />)}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
      {items.map(({ icon: Icon, label, value }) => (
        <div
          key={label}
          className="bg-slate-900 border border-slate-800 rounded-xl px-4 py-3 flex items-center gap-3"
        >
          <div className="w-8 h-8 rounded-lg bg-emerald-900/40 flex items-center justify-center flex-shrink-0">
            <Icon size={15} className="text-emerald-400" />
          </div>
          <div>
            <p className="text-lg font-bold text-slate-100 leading-none">{value.toLocaleString()}</p>
            <p className="text-xs text-slate-500 mt-0.5">{label}</p>
          </div>
        </div>
      ))}
    </div>
  );
}
