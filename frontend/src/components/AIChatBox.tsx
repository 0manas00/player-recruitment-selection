"use client";
import { useState, useRef, useEffect } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Message {
  role: "user" | "assistant";
  text: string;
}

const SUGGESTIONS = [
  "Who is the best value batter?",
  "Find bowlers with economy under 7",
  "Compare top 3 all-rounders",
  "What squad gaps exist?",
];

export default function AIChatBox() {
  const [open,     setOpen]     = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      text: "Hi! I'm ScoutIQ's AI assistant powered by IBM Granite. Ask me anything about players, squad gaps, or recruitment strategy.",
    },
  ]);
  const [input,   setInput]   = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (open) bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, open]);

  async function send(text?: string) {
    const q = (text ?? input).trim();
    if (!q || loading) return;
    setInput("");
    const next: Message[] = [...messages, { role: "user", text: q }];
    setMessages(next);
    setLoading(true);

    try {
      const res  = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: q }),
      });
      const data = await res.json();
      setMessages([...next, { role: "assistant", text: data.reply || "No response." }]);
    } catch {
      setMessages([...next, {
        role: "assistant",
        text: "⚠ Could not reach the API. Make sure the backend is running on port 8000.",
      }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      {/* ── Floating toggle button ────────────────────── */}
      <button
        onClick={() => setOpen(o => !o)}
        className="chat-fab"
        title="ScoutIQ AI Assistant"
        aria-label="Toggle AI Chat"
      >
        {open ? (
          <span className="text-lg leading-none">✕</span>
        ) : (
          <span className="text-lg leading-none">💬</span>
        )}
        {!open && (
          <span className="chat-fab-badge">AI</span>
        )}
      </button>

      {/* ── Chat panel ───────────────────────────────── */}
      {open && (
        <div className="chat-panel">
          {/* Header */}
          <div className="chat-header">
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
              <span className="font-semibold text-sm">ScoutIQ AI</span>
            </div>
            <span className="text-xs text-gray-400 ml-1">IBM Granite · watsonx</span>
            <button
              onClick={() => setOpen(false)}
              className="ml-auto text-gray-400 hover:text-white text-sm leading-none"
            >
              ✕
            </button>
          </div>

          {/* Messages */}
          <div className="chat-messages">
            {messages.map((m, i) => (
              <div key={i} className={`chat-bubble-wrap ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                {m.role === "assistant" && (
                  <span className="chat-avatar">G</span>
                )}
                <div className={`chat-bubble ${m.role === "user" ? "chat-bubble-user" : "chat-bubble-ai"}`}>
                  {m.text}
                </div>
              </div>
            ))}
            {loading && (
              <div className="chat-bubble-wrap justify-start">
                <span className="chat-avatar">G</span>
                <div className="chat-bubble chat-bubble-ai">
                  <span className="chat-typing">
                    <span /><span /><span />
                  </span>
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {/* Quick suggestions */}
          {messages.length <= 1 && (
            <div className="chat-suggestions">
              {SUGGESTIONS.map(s => (
                <button key={s} onClick={() => send(s)} className="chat-suggestion-chip">
                  {s}
                </button>
              ))}
            </div>
          )}

          {/* Input */}
          <div className="chat-input-row">
            <input
              className="chat-input"
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key === "Enter" && send()}
              placeholder="Ask about players, stats, gaps…"
              disabled={loading}
            />
            <button
              className="chat-send-btn"
              onClick={() => send()}
              disabled={loading || !input.trim()}
            >
              ➤
            </button>
          </div>
        </div>
      )}
    </>
  );
}
