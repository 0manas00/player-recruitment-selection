import type { Metadata } from "next";
import "./globals.css";
import Sidebar from "@/components/Sidebar";
import AIChatBox from "@/components/AIChatBox";

export const metadata: Metadata = {
  title: "ScoutIQ — Player Recruitment Intelligence",
  description: "AI-powered T20/IPL scouting platform powered by IBM watsonx & Granite",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-carbon-surface flex flex-col">

        {/* ── Top bar ─────────────────────────────────────── */}
        <header className="topbar">
          <div className="flex items-center gap-3">
            {/* IBM logo dot */}
            <span className="w-6 h-6 rounded-sm bg-carbon-blue flex items-center justify-center">
              <span className="text-white font-bold text-xs leading-none">IQ</span>
            </span>
            <span className="font-mono text-xs text-gray-400 tracking-widest uppercase hidden sm:block">
              IBM watsonx
            </span>
            <span className="text-white font-semibold text-base ml-1">ScoutIQ</span>
          </div>
          <span className="text-gray-400 text-xs ml-auto hidden md:block">
            T20 / IPL Recruitment Intelligence Agent
          </span>
        </header>

        {/* ── Body: sidebar + main ─────────────────────────── */}
        <div className="flex flex-1 overflow-hidden">
          <Sidebar />

          {/* scrollable page area */}
          <main className="flex-1 overflow-y-auto p-6">
            <div className="max-w-6xl mx-auto">
              {children}
            </div>
          </main>
        </div>

        {/* ── AI Chat Box pinned bottom-left ───────────────── */}
        <AIChatBox />
      </body>
    </html>
  );
}
