"use client";

import { useState, useRef, useEffect } from "react";
import { Send, Bot, User, Loader2, BookOpen, Zap, ChevronDown } from "lucide-react";
import { api } from "@/lib/api";
import type { QueryResponse } from "@/types";
import SourceCard from "./SourceCard";
import { cn } from "@/lib/utils";

interface Message {
  id:       string;
  role:     "user" | "assistant";
  text:     string;
  response?: QueryResponse;
  loading?: boolean;
}

const SUGGESTIONS = [
  "What is the meal expense limit?",
  "How do I submit an expense claim?",
  "What are the steps to deploy to production?",
  "How many days of notice for international travel?",
  "What are core working hours for remote employees?",
  "How do I get GCP access?",
];

interface Props {
  categoryFilter: string | null;
}

export default function ChatPanel({ categoryFilter }: Props) {
  const [messages, setMessages]   = useState<Message[]>([
    {
      id:   "welcome",
      role: "assistant",
      text: "Hi! I'm DocuPilot. Ask me anything about your company's internal documents — policies, processes, onboarding guides, and more. I'll cite my sources.",
    },
  ]);
  const [input, setInput]         = useState("");
  const [showSources, setShowSources] = useState<Record<string, boolean>>({});
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function send(question?: string) {
    const q = (question ?? input).trim();
    if (!q) return;
    setInput("");

    const userMsg: Message = { id: `u_${Date.now()}`, role: "user", text: q };
    const botId = `b_${Date.now()}`;
    const botMsg: Message = { id: botId, role: "assistant", text: "", loading: true };

    setMessages(prev => [...prev, userMsg, botMsg]);

    try {
      const res = await api.query({
        question: q,
        top_k: 4,
        category: categoryFilter ?? undefined,
      });
      setMessages(prev =>
        prev.map(m =>
          m.id === botId
            ? { ...m, text: res.answer, response: res, loading: false }
            : m
        )
      );
    } catch (e: unknown) {
      setMessages(prev =>
        prev.map(m =>
          m.id === botId
            ? { ...m, text: `⚠️ ${e instanceof Error ? e.message : "Failed to reach API"}`, loading: false }
            : m
        )
      );
    }
  }

  function toggleSources(id: string) {
    setShowSources(prev => ({ ...prev, [id]: !prev[id] }));
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl flex flex-col h-full min-h-[600px]">
      {/* Header */}
      <div className="px-5 py-3.5 border-b border-slate-800 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Bot size={15} className="text-emerald-400" />
          <span className="text-sm font-semibold text-slate-200">DocuPilot AI</span>
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" style={{ animation: "pulse 2s infinite" }} />
        </div>
        {categoryFilter && (
          <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-900/40 text-emerald-400 border border-emerald-900">
            Filtered: {categoryFilter}
          </span>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
        {messages.map(msg => (
          <div
            key={msg.id}
            className={cn(
              "fade-up flex gap-3",
              msg.role === "user" ? "flex-row-reverse" : "flex-row"
            )}
          >
            {/* Avatar */}
            <div className={cn(
              "w-7 h-7 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5",
              msg.role === "user"
                ? "bg-emerald-700"
                : "bg-slate-800 border border-slate-700"
            )}>
              {msg.role === "user"
                ? <User size={13} className="text-white" />
                : <Bot size={13} className="text-emerald-400" />}
            </div>

            {/* Bubble */}
            <div className={cn(
              "max-w-[88%] rounded-2xl px-4 py-3 text-sm",
              msg.role === "user"
                ? "bg-emerald-700 text-white rounded-tr-sm"
                : "bg-slate-800 text-slate-200 rounded-tl-sm"
            )}>
              {msg.loading ? (
                <Loader2 size={15} className="animate-spin text-slate-400" />
              ) : (
                <>
                  {/* Answer text */}
                  <div
                    className="answer-body leading-relaxed whitespace-pre-wrap"
                    dangerouslySetInnerHTML={{
                      __html: msg.text
                        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
                        .replace(/^- /gm, "• ")
                    }}
                  />

                  {/* Sources toggle */}
                  {msg.response && msg.response.sources.length > 0 && (
                    <div className="mt-3">
                      <button
                        onClick={() => toggleSources(msg.id)}
                        className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition-colors"
                      >
                        <BookOpen size={11} />
                        {msg.response.sources.length} source{msg.response.sources.length > 1 ? "s" : ""}
                        <ChevronDown
                          size={11}
                          className={cn("transition-transform", showSources[msg.id] && "rotate-180")}
                        />
                      </button>

                      {showSources[msg.id] && (
                        <div className="mt-2 space-y-1.5">
                          {msg.response.sources.map((src, i) => (
                            <SourceCard key={`${src.doc_id}-${src.chunk_id}`} source={src} index={i + 1} />
                          ))}
                        </div>
                      )}
                    </div>
                  )}

                  {/* Meta */}
                  {msg.response && (
                    <div className="mt-2 flex items-center gap-3 text-xs text-slate-600">
                      <span className="flex items-center gap-1">
                        <Zap size={10} />
                        {msg.response.processing_ms}ms
                      </span>
                      <span>confidence {Math.round(msg.response.confidence * 100)}%</span>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      {/* Suggestion chips */}
      <div className="px-4 pb-2 flex gap-2 overflow-x-auto">
        {SUGGESTIONS.map(s => (
          <button
            key={s}
            onClick={() => send(s)}
            className="flex-shrink-0 text-xs px-3 py-1.5 rounded-full bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-slate-200 border border-slate-700 transition-colors"
          >
            {s}
          </button>
        ))}
      </div>

      {/* Input */}
      <div className="px-4 pb-4">
        <div className="flex gap-2 bg-slate-800 border border-slate-700 rounded-xl p-2">
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === "Enter" && send()}
            placeholder="Ask about policies, processes, onboarding…"
            className="flex-1 bg-transparent text-sm text-slate-200 placeholder:text-slate-600 outline-none px-2"
          />
          <button
            onClick={() => send()}
            disabled={!input.trim()}
            className="w-8 h-8 rounded-lg bg-emerald-700 hover:bg-emerald-600 disabled:bg-slate-700 disabled:cursor-not-allowed flex items-center justify-center transition-colors"
          >
            <Send size={13} className="text-white" />
          </button>
        </div>
      </div>
    </div>
  );
}
