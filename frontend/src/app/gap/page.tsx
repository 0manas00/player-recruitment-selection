"use client";
import { useEffect, useState } from "react";
import { fetchPlayers, gapAnalysis } from "@/lib/api";
import PlayerCard from "@/components/PlayerCard";

export default function GapPage() {
  const [allPlayers, setAll]     = useState<any[]>([]);
  const [roster,     setRoster]  = useState<number[]>([]);
  const [result,     setResult]  = useState<any>(null);
  const [loading,    setLoading] = useState(false);

  useEffect(() => {
    fetchPlayers({ limit: 100 }).then(d => setAll(d.players || []));
  }, []);

  function toggle(id: number) {
    setRoster(prev => prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]);
  }

  async function run() {
    if (roster.length < 3) return;
    setLoading(true);
    const data = await gapAnalysis(roster);
    setResult(data);
    setLoading(false);
  }

  const severityClass = (s: string) =>
    s === "HIGH" ? "risk-high" : "risk-mid";

  return (
    <div className="space-y-6">
      <div>
        <h1>Team Gap & Weakness Detector</h1>
        <p className="text-carbon-muted text-sm mt-1">
          Select your current roster (min 3 players); IBM Granite analyses squad balance
          and auto-recommends players to fill exact gaps.
        </p>
      </div>

      {/* Roster selector */}
      <div className="card">
        <div className="flex items-center justify-between mb-3">
          <h3>Build Roster ({roster.length} selected)</h3>
          <button
            className="btn-primary"
            onClick={run}
            disabled={roster.length < 3 || loading}
          >
            {loading ? "Analysing…" : "Detect Gaps"}
          </button>
        </div>
        <div className="max-h-72 overflow-y-auto space-y-1">
          {allPlayers.map(p => (
            <label key={p.id} className="flex items-center gap-3 p-2 rounded hover:bg-carbon-surface cursor-pointer">
              <input
                type="checkbox"
                checked={roster.includes(p.id)}
                onChange={() => toggle(p.id)}
                className="accent-carbon-blue"
              />
              <span className="text-sm font-medium">{p.name}</span>
              <span className="text-xs text-carbon-muted ml-auto">{p.role} · {p.nationality}</span>
            </label>
          ))}
        </div>
      </div>

      {result && (
        <>
          {/* Gap Summary AI */}
          <div className="card border-l-4 border-carbon-blue">
            <h3 className="mb-2">IBM Granite Gap Briefing</h3>
            <p className="text-sm text-carbon-text leading-relaxed whitespace-pre-wrap">{result.ai_summary}</p>
          </div>

          {/* Gaps list */}
          <div className="space-y-4">
            {result.suggestions.map((s: any, i: number) => (
              <div key={i} className="card space-y-3">
                <div className="flex items-center gap-3">
                  <span className={severityClass(s.gap.severity)}>{s.gap.severity}</span>
                  <span className="font-medium text-sm">
                    {s.gap.description || `${s.gap.role} deficit (have ${s.gap.have}, need ${s.gap.need})`}
                  </span>
                </div>
                <div>
                  <p className="text-xs text-carbon-muted uppercase tracking-widest mb-2">Recommended Recruits</p>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    {s.recommended_players.map((p: any) => (
                      <PlayerCard key={p.id} player={p} />
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
