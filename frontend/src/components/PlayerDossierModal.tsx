"use client";
import { useEffect, useState } from "react";
import { fetchPlayer, fetchAnalysis, fetchDossier } from "@/lib/api";
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis,
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer,
} from "recharts";

interface Props {
  playerId: number;
  onClose: () => void;
}

export default function PlayerDossierModal({ playerId, onClose }: Props) {
  const [player,   setPlayer]   = useState<any>(null);
  const [analysis, setAnalysis] = useState<any>(null);
  const [dossier,  setDossier]  = useState<string>("");
  const [tab,      setTab]      = useState<"overview"|"analysis"|"dossier">("overview");

  useEffect(() => {
    fetchPlayer(playerId).then(setPlayer);
    fetchAnalysis(playerId).then(d => setAnalysis(d.analysis));
    fetchDossier(playerId).then(d => setDossier(d.dossier || ""));
  }, [playerId]);

  if (!player) return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <div className="card w-full max-w-2xl p-8 text-center text-carbon-muted">Loading dossier…</div>
    </div>
  );

  const radarData = analysis ? [
    { axis: "Attacking",    value: analysis.attacking_impact_score        ?? 0 },
    { axis: "Defensive",   value: analysis.defensive_contribution_score   ?? 0 },
    { axis: "Consistency", value: analysis.consistency_score              ?? 0 },
    { axis: "Pressure",    value: analysis.pressure_performance_score     ?? 0 },
    { axis: "Availability",value: 100 - (analysis.injury_risk_longevity_score ?? 50) },
  ] : [];

  // Mock career trend: use consistency + noise for sparkline
  const trendData = Array.from({ length: 8 }, (_, i) => ({
    season: `S${i + 1}`,
    score: Math.max(20, Math.min(99, (player.consistency_rating || 70) + (Math.random() - 0.5) * 20)),
  }));

  return (
    <div
      className="fixed inset-0 bg-black/50 flex items-end md:items-center justify-center z-50 p-4"
      onClick={e => { if (e.target === e.currentTarget) onClose(); }}
    >
      <div className="bg-white w-full max-w-3xl rounded-lg shadow-xl max-h-[90vh] flex flex-col">
        {/* Header */}
        <div className="flex items-start justify-between p-5 border-b border-carbon-border">
          <div>
            <h2 className="text-lg font-semibold">{player.name}</h2>
            <p className="text-xs text-carbon-muted">
              {player.role} · {player.nationality} · Age {player.age}
              {player.current_ipl_team && ` · ${player.current_ipl_team}`}
            </p>
          </div>
          <button onClick={onClose} className="text-carbon-muted hover:text-carbon-text text-xl leading-none">×</button>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-carbon-border px-5">
          {(["overview", "analysis", "dossier"] as const).map(t => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`py-2 px-4 text-sm capitalize border-b-2 transition-colors ${
                tab === t
                  ? "border-carbon-blue text-carbon-blue font-medium"
                  : "border-transparent text-carbon-muted hover:text-carbon-text"
              }`}
            >
              {t}
            </button>
          ))}
        </div>

        {/* Content */}
        <div className="overflow-y-auto flex-1 p-5">
          {tab === "overview" && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {[
                  ["Fit Score", `${player.fit_score}%`],
                  ["Market Value", `₹${player.market_value_cr} cr`],
                  ["ROI Index", player.roi_index],
                  ["Availability", `${player.availability_pct}%`],
                  ["Matches", player.matches],
                  ["Strike Rate", player.strike_rate ?? "—"],
                  ["Economy", player.economy_rate ?? "—"],
                  ["Wickets", player.wickets ?? "—"],
                ].map(([label, val]) => (
                  <div key={label as string} className="bg-carbon-surface rounded p-3">
                    <p className="text-xs text-carbon-muted">{label}</p>
                    <p className="font-mono font-semibold text-sm">{val}</p>
                  </div>
                ))}
              </div>

              {/* Career trend sparkline */}
              <div>
                <h3 className="text-xs text-carbon-muted uppercase tracking-widest mb-2">Performance Trend</h3>
                <ResponsiveContainer width="100%" height={80}>
                  <LineChart data={trendData}>
                    <Line type="monotone" dataKey="score" stroke="#0f62fe" strokeWidth={2} dot={false} />
                    <XAxis dataKey="season" hide />
                    <YAxis domain={[0, 100]} hide />
                    <Tooltip />
                  </LineChart>
                </ResponsiveContainer>
              </div>

              {/* Scouting report snippet */}
              {player.documents?.[0] && (
                <div className="bg-carbon-surface rounded p-3 text-xs text-carbon-muted leading-relaxed max-h-32 overflow-y-auto">
                  <p className="font-medium text-carbon-text mb-1">Scouting Report (excerpt)</p>
                  {player.documents[0].content.slice(0, 400)}…
                </div>
              )}
            </div>
          )}

          {tab === "analysis" && analysis && (
            <div className="space-y-4">
              <div className="flex justify-center">
                <RadarChart outerRadius={100} width={360} height={260} data={radarData}>
                  <PolarGrid stroke="#e0e0e0" />
                  <PolarAngleAxis dataKey="axis" tick={{ fontSize: 11, fill: "#525252" }} />
                  <Radar name="Score" dataKey="value" stroke="#0f62fe" fill="#0f62fe" fillOpacity={0.15} />
                </RadarChart>
              </div>
              <div className="grid grid-cols-2 gap-3">
                {[
                  ["Attacking Impact",    analysis.attacking_impact_score],
                  ["Defensive Contribution", analysis.defensive_contribution_score],
                  ["Consistency",         analysis.consistency_score],
                  ["Pressure Performance",analysis.pressure_performance_score],
                  ["Injury Risk",         analysis.injury_risk_longevity_score],
                  ["Overall Composite",   analysis.overall_composite_score],
                ].map(([label, val]) => (
                  <div key={label as string} className="bg-carbon-surface rounded p-3">
                    <p className="text-xs text-carbon-muted">{label}</p>
                    <div className="flex items-center gap-2 mt-1">
                      <div className="flex-1 bg-carbon-border rounded-full h-1.5">
                        <div
                          className="h-1.5 rounded-full bg-carbon-blue"
                          style={{ width: `${Math.min(100, val as number)}%` }}
                        />
                      </div>
                      <span className="font-mono text-xs font-medium">{(val as number)?.toFixed(1)}</span>
                    </div>
                  </div>
                ))}
              </div>
              <div className="bg-carbon-surface rounded p-3 text-sm">
                <span className="text-carbon-muted text-xs">AI Verdict: </span>
                <span className="italic">{analysis.one_line_verdict}</span>
              </div>
            </div>
          )}

          {tab === "dossier" && (
            <div className="text-sm text-carbon-text leading-relaxed whitespace-pre-wrap">
              {dossier || <span className="text-carbon-muted">Generating IBM Granite dossier…</span>}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
