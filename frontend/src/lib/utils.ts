import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function relativeTime(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1)  return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24)  return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

export const CATEGORY_COLORS: Record<string, string> = {
  policy:     "bg-blue-950 text-blue-400 border-blue-900",
  onboarding: "bg-emerald-950 text-emerald-400 border-emerald-900",
  process:    "bg-amber-950 text-amber-400 border-amber-900",
  general:    "bg-slate-800 text-slate-400 border-slate-700",
};

export const CATEGORY_DOT: Record<string, string> = {
  policy:     "bg-blue-400",
  onboarding: "bg-emerald-400",
  process:    "bg-amber-400",
  general:    "bg-slate-400",
};
