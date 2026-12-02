"use client";
import { useEffect, useState } from "react";
import { fetchPlayers } from "@/lib/api";
import PlayerCard from "@/components/PlayerCard";

const ROLES = ["All", "Batter", "Bowler", "All-rounder", "Wicket-keeper Batter"];
const SORTS  = [
  { label: "Fit Score",    value: "fit_score" },
  { label: "ROI Index",    value: "roi_index" },
  { label: "Strike Rate",  value: "strike_rate" },
  { label: "Economy",      value: "economy_rate" },
  { label: "Market Value", value: "market_value_cr" },
];

export default function PlayersPage() {
  const [players, setPlayers] = useState<any[]>([]);
  const [total,   setTotal]   = useState(0);
  const [role,    setRole]    = useState("All");
  const [sort,    setSort]    = useState("fit_score");
  const [loading, setLoading] = useState(false);
  const [page,    setPage]    = useState(0);
  const PAGE_SIZE = 15;

  useEffect(() => {
    setLoading(true);
    const params: Record<string, string | number> = {
      limit: PAGE_SIZE,
      offset: page * PAGE_SIZE,
      sort_by: sort,
    };
    if (role !== "All") params.role = role;
    fetchPlayers(params).then(d => {
      setPlayers(d.players || []);
      setTotal(d.total || 0);
      setLoading(false);
    });
  }, [role, sort, page]);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center gap-3 justify-between">
        <h1>All Players <span className="text-carbon-muted text-base font-normal">({total})</span></h1>
        <div className="flex gap-2 flex-wrap">
          {/* Role filter */}
          <div className="flex gap-1">
            {ROLES.map(r => (
              <button
                key={r}
                onClick={() => { setRole(r); setPage(0); }}
                className={`px-3 py-1.5 rounded text-xs font-medium border transition-colors ${
                  role === r
                    ? "bg-carbon-blue text-white border-carbon-blue"
                    : "bg-white text-carbon-muted border-carbon-border hover:border-carbon-blue"
                }`}
              >
                {r}
              </button>
            ))}
          </div>
          {/* Sort */}
          <select
            className="input w-auto text-xs"
            value={sort}
            onChange={e => { setSort(e.target.value); setPage(0); }}
          >
            {SORTS.map(s => <option key={s.value} value={s.value}>{s.label}</option>)}
          </select>
        </div>
      </div>

      {loading ? (
        <p className="text-carbon-muted text-center py-12">Loading…</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {players.map(p => <PlayerCard key={p.id} player={p} />)}
        </div>
      )}

      {/* Pagination */}
      <div className="flex gap-2 justify-center pt-2">
        <button className="btn-ghost" disabled={page === 0} onClick={() => setPage(p => p - 1)}>← Prev</button>
        <span className="text-xs text-carbon-muted self-center">
          Page {page + 1} of {Math.ceil(total / PAGE_SIZE)}
        </span>
        <button
          className="btn-ghost"
          disabled={(page + 1) * PAGE_SIZE >= total}
          onClick={() => setPage(p => p + 1)}
        >
          Next →
        </button>
      </div>
    </div>
  );
}
