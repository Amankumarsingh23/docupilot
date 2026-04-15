"use client";

import { ChevronDown, ChevronUp, BookOpen } from "lucide-react";
import { useState } from "react";
import type { ChunkResult } from "@/types";
import { cn, CATEGORY_COLORS } from "@/lib/utils";

interface Props {
  source: ChunkResult;
  index:  number;
  category?: string;
}

export default function SourceCard({ source, index, category }: Props) {
  const [expanded, setExpanded] = useState(false);
  const scorePercent = Math.round(source.score * 100);

  return (
    <div className="bg-slate-800/50 border border-slate-700/60 rounded-xl overflow-hidden">
      <button
        onClick={() => setExpanded(v => !v)}
        className="w-full flex items-center gap-3 px-4 py-3 hover:bg-slate-800 transition-colors text-left"
      >
        {/* Source number */}
        <span className="w-5 h-5 rounded-full bg-emerald-700/60 text-emerald-300 text-xs font-bold flex items-center justify-center flex-shrink-0">
          {index}
        </span>

        <BookOpen size={12} className="text-slate-500 flex-shrink-0" />

        <div className="flex-1 min-w-0">
          <p className="text-xs font-medium text-slate-200 truncate">{source.title}</p>
          <p className="text-xs text-slate-500 truncate">chunk #{source.chunk_id}</p>
        </div>

        {/* Relevance bar */}
        <div className="flex items-center gap-2 flex-shrink-0">
          <div className="w-16 h-1.5 bg-slate-700 rounded-full overflow-hidden">
            <div
              className={cn(
                "h-full rounded-full transition-all",
                scorePercent >= 60 ? "bg-emerald-500" :
                scorePercent >= 30 ? "bg-amber-500" : "bg-slate-500"
              )}
              style={{ width: `${Math.min(scorePercent * 2, 100)}%` }}
            />
          </div>
          <span className="text-xs text-slate-500 w-8 text-right">{scorePercent}%</span>
        </div>

        {expanded
          ? <ChevronUp size={13} className="text-slate-500 flex-shrink-0" />
          : <ChevronDown size={13} className="text-slate-500 flex-shrink-0" />}
      </button>

      {expanded && (
        <div className="px-4 pb-3 border-t border-slate-700/50">
          <p className="text-xs text-slate-400 leading-relaxed mt-3 font-mono whitespace-pre-wrap">
            {source.text}
          </p>
        </div>
      )}
    </div>
  );
}
