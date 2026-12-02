"use client";
import { useEffect, useState } from "react";
import { fetchPlayers, comparePlayers } from "@/lib/api";
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, Legend, ResponsiveContainer,
} from "recharts";

const COLORS = ["#0f62fe", "#6929c4", "#198038"];

export default function ComparePage() {
  const [allPlayers, setAll]     = useState<any[]>([]);
  const [selected,   setSelected] = useState<number[]>([]);
  const [result,     setResult]   = useState<any>(null);
  const [loading,    setLoading]  = useState(false);

  useEffect(() => {
    fetchPlayers({ limit: 100 }).then(d => setAll(d.players || []));
  }, []);

  function toggle(id: number) {
    setSelected(prev =>
      prev.includes(id) ? prev.filter(x => x !== id) : prev.length < 3 ? [...prev, id] : prev
    );
  }

  async function run() {
    if (selected.length < 2) return;
    setLoading(true);
    const data = await comparePlayers(selected);
    setResult(data);
    setLoading(false);
  }

  // Build radar data: merge all players into a combined axis set
  const radarAxes = ["strike_rate", "batting_avg", "economy_rate", "consistency_rating", "pressure_index", "fit_score"];
  const axisLabels: Record<string, string> = {
    strike_rate: "Strike Rate", batting_avg: "Batting Avg", economy_rate: "Economy",
    consistency_rating: "Consistency", pressure_index: "Pressure", fit_score: "Fit Score",
  };
  // Normalise values to 0-100
  const normMax: Record<string, number> = {
    strike_rate: 200, batting_avg: 60, economy_rate: 12,
    consistency_rating: 100, pressure_index: 100, fit_score: 100,
  };

  const radarData = radarAxes.map(axis => {
    const entry: any = { axis: axisLabels[axis] };
    if (result) {
      result.players.forEach((p: any, i: number) => {
        const raw = p[axis] ?? 0;
        // For economy: invert (lower is better)
        const norm = axis === "economy_rate"
          ? Math.max(0, 100 - (raw / normMax[axis]) * 100)
          : (raw / normMax[axis]) * 100;
        entry[`p${i}`] = Math.min(100, Math.round(norm));
      });
    }
    return entry;
  });

  return (
    <div className="space-y-6">
      <div>
        <h1>Head-to-Head Comparison</h1>
        <p className="text-carbon-muted text-sm mt-1">Select 2–3 players to compare with AI verdict</p>
      </div>

      {/* Player selector */}
      <div className="card">
        <h3 className="mb-3">Select Players ({selected.length}/3)</h3>
        <div className="max-h-64 overflow-y-auto space-y-1">
          {allPlayers.map(p => (
            <label key={p.id} className="flex items-center gap-3 p-2 rounded hover:bg-carbon-surface cursor-pointer">
              <input
                type="checkbox"
                checked={selected.includes(p.id)}
                onChange={() => toggle(p.id)}
                className="accent-carbon-blue"
                disabled={!selected.includes(p.id) && selected.length >= 3}
              />
              <span className="text-sm font-medium">{p.name}</span>
              <span className="text-xs text-carbon-muted ml-auto">{p.role} · Fit {p.fit_score}%</span>
            </label>
          ))}
        </div>
        <button
          className="btn-primary mt-3 w-full"
          onClick={run}
          disabled={selected.length < 2 || loading}
        >
          {loading ? "Comparing…" : "Run Comparison"}
        </button>
      </div>

      {result && (
        <>
          {/* Radar Chart */}
          <div className="card">
            <h3 className="mb-4">Multi-Axis Radar</h3>
            <ResponsiveContainer width="100%" height={320}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="#e0e0e0" />
                <PolarAngleAxis dataKey="axis" tick={{ fontSize: 11, fill: "#525252" }} />
                {result.players.map((p: any, i: number) => (
                  <Radar
                    key={p.id}
                    name={p.name}
                    dataKey={`p${i}`}
                    stroke={COLORS[i]}
                    fill={COLORS[i]}
                    fillOpacity={0.1}
                  />
                ))}
                <Legend />
              </RadarChart>
            </ResponsiveContainer>
          </div>

          {/* Stats Table */}
          <div className="card overflow-x-auto">
            <h3 className="mb-3">Statistical Breakdown</h3>
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-carbon-border">
                  <th className="text-left py-2 text-carbon-muted font-medium">Metric</th>
                  {result.players.map((p: any) => (
                    <th key={p.id} className="text-left py-2 text-carbon-muted font-medium">{p.name}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {[
                  ["Fit Score", "fit_score"],
                  ["Strike Rate", "strike_rate"],
                  ["Batting Avg", "batting_avg"],
                  ["Economy", "economy_rate"],
                  ["Wickets", "wickets"],
                  ["Consistency", "consistency_rating"],
                  ["Pressure Index", "pressure_index"],
                  ["Injury Risk", "injury_risk_score"],
                  ["Market Value (₹ cr)", "market_value_cr"],
                  ["ROI Index", "roi_index"],
                ].map(([label, key]) => (
                  <tr key={key} className="table-row">
                    <td className="py-2 text-carbon-muted">{label}</td>
                    {result.players.map((p: any) => (
                      <td key={p.id} className="py-2 font-mono">{p[key] ?? "—"}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* AI Verdict */}
          <div className="card border-l-4 border-carbon-blue">
            <h3 className="mb-2">IBM Granite AI Verdict</h3>
            <p className="text-sm text-carbon-text leading-relaxed whitespace-pre-wrap">{result.verdict}</p>
          </div>
        </>
      )}
    </div>
  );
}
