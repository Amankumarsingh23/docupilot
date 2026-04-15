import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter", display: "swap" });
const mono  = JetBrains_Mono({ subsets: ["latin"], variable: "--font-mono", display: "swap" });

export const metadata: Metadata = {
  title: "DocuPilot — Internal Document Q&A",
  description: "Ask anything about your company's internal documents. Powered by RAG + Claude AI.",
  authors: [{ name: "Aman Kumar Singh" }],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${inter.variable} ${mono.variable}`}>
      <body className="bg-slate-950 text-slate-100 antialiased min-h-screen font-sans">
        {children}
      </body>
    </html>
  );
}
