"use client";
import { useEffect, useState } from "react";
import { fetchKPI, fetchPlayers, nlSearch } from "@/lib/api";
import PlayerCard from "@/components/PlayerCard";
import KPICard from "@/components/KPICard";

export default function DashboardPage() {
  const [kpi, setKpi]           = useState<any>(null);
  const [players, setPlayers]   = useState<any[]>([]);
  const [loading, setLoading]   = useState(true);
  const [nlQuery, setNlQuery]   = useState("");
  const [searching, setSearching] = useState(false);
  const [results, setResults]   = useState<any[] | null>(null);

  useEffect(() => {
    Promise.all([fetchKPI(), fetchPlayers({ limit: 12, sort_by: "fit_score" })]).then(
      ([k, p]) => { setKpi(k); setPlayers(p.players || []); setLoading(false); }
    );
  }, []);

  async function handleNLSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!nlQuery.trim()) return;
    setSearching(true);
    const data = await nlSearch(nlQuery);
    setResults(data.results || []);
    setSearching(false);
  }

  if (loading) return <div className="text-carbon-muted text-center py-20">Loading ScoutIQ…</div>;

  const displayPlayers = results ?? players;

  return (
    <div className="space-y-6">
      {/* KPI Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <KPICard
          title="Total Scouted Pool"
          value={kpi?.total_scouted ?? "—"}
          subtitle="Players in IBM Cloud PostgreSQL"
          accent="blue"
        />
        <KPICard
          title="Top Bargain Pick"
          value={kpi?.top_bargain_pick?.name ?? "—"}
          subtitle={`ROI Index: ${kpi?.top_bargain_pick?.roi_index ?? "—"} · ₹${kpi?.top_bargain_pick?.market_value_cr ?? "—"} cr`}
          accent="green"
        />
        <KPICard
          title="Squad Gap Alert"
          value="⚠ Detected"
          subtitle={kpi?.squad_gap_alert ?? "Run gap analysis"}
          accent="yellow"
        />
      </div>

      {/* NL Search */}
      <div className="card">
        <h2 className="mb-3">Natural Language Scouting Search</h2>
        <p className="text-carbon-muted text-xs mb-3">
          Powered by IBM Granite NL→SQL + pgvector hybrid retrieval
        </p>
        <form onSubmit={handleNLSearch} className="flex gap-2">
          <input
            className="input flex-1"
            value={nlQuery}
            onChange={e => setNlQuery(e.target.value)}
            placeholder='e.g. "Aggressive middle-order batter under 24 with 140+ strike rate against spin and low injury risk"'
          />
          <button className="btn-primary" disabled={searching}>
            {searching ? "Searching…" : "Search"}
          </button>
          {results && (
            <button type="button" className="btn-ghost" onClick={() => { setResults(null); setNlQuery(""); }}>
              Clear
            </button>
          )}
        </form>
        {results !== null && (
          <p className="text-xs text-carbon-muted mt-2">
            Showing {results.length} hybrid search results for "<em>{nlQuery}</em>"
          </p>
        )}
      </div>

      {/* Player Cards Grid */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h2>{results ? "Search Results" : "Top Recommended Players"}</h2>
          <a href="/players" className="text-carbon-blue text-xs hover:underline">View all →</a>
        </div>
        {displayPlayers.length === 0 ? (
          <p className="text-carbon-muted">No players found.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {displayPlayers.map((p: any) => (
              <PlayerCard key={p.id} player={p} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
