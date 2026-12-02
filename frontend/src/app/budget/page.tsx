"use client";
import { useState } from "react";
import { budgetSimulate } from "@/lib/api";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";
import PlayerCard from "@/components/PlayerCard";

export default function BudgetPage() {
  const [budget,  setBudget]  = useState(80);
  const [slots,   setSlots]   = useState(11);
  const [result,  setResult]  = useState<any>(null);
  const [loading, setLoading] = useState(false);

  async function run(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    const data = await budgetSimulate(budget, slots);
    setResult(data);
    setLoading(false);
  }

  const roleColors: Record<string, string> = {
    "Batter": "#0f62fe",
    "Bowler": "#6929c4",
    "All-rounder": "#198038",
    "Wicket-keeper Batter": "#f1c21b",
  };

  const roleChart = result
    ? Object.entries(result.role_breakdown).map(([role, count]) => ({ role, count }))
    : [];

  return (
    <div className="space-y-6">
      <div>
        <h1>Moneyball Budget & Auction Simulator</h1>
        <p className="text-carbon-muted text-sm mt-1">
          Set a budget cap and squad slots; ScoutIQ builds an optimal squad maximizing fit score per rupee.
        </p>
      </div>

      <form onSubmit={run} className="card grid grid-cols-2 md:grid-cols-4 gap-4 items-end">
        <div>
          <label className="text-xs text-carbon-muted block mb-1">Budget Cap (₹ crore)</label>
          <input
            type="number"
            className="input"
            value={budget}
            min={5}
            max={500}
            onChange={e => setBudget(Number(e.target.value))}
          />
        </div>
        <div>
          <label className="text-xs text-carbon-muted block mb-1">Squad Slots</label>
          <input
            type="number"
            className="input"
            value={slots}
            min={5}
            max={25}
            onChange={e => setSlots(Number(e.target.value))}
          />
        </div>
        <div className="col-span-2 md:col-span-2">
          <button className="btn-primary w-full" disabled={loading}>
            {loading ? "Optimizing…" : "Run Moneyball Optimizer"}
          </button>
        </div>
      </form>

      {result && (
        <>
          {/* KPI Summary */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              ["Players Selected", result.players_selected],
              ["Total Cost (₹ cr)", result.total_cost_cr],
              ["Remaining Budget", `₹${result.remaining_budget_cr} cr`],
              ["Avg Fit Score", `${result.avg_fit_score}%`],
            ].map(([label, val]) => (
              <div key={label as string} className="card text-center">
                <p className="text-xs text-carbon-muted uppercase tracking-widest">{label}</p>
                <p className="text-xl font-semibold mt-1">{val}</p>
              </div>
            ))}
          </div>

          {/* Role distribution chart */}
          <div className="card">
            <h3 className="mb-3">Role Distribution</h3>
            <ResponsiveContainer width="100%" height={160}>
              <BarChart data={roleChart} layout="vertical">
                <XAxis type="number" tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="role" tick={{ fontSize: 11 }} width={160} />
                <Tooltip />
                <Bar dataKey="count" radius={[0, 4, 4, 0]}>
                  {roleChart.map((entry) => (
                    <Cell key={entry.role} fill={roleColors[entry.role] || "#525252"} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Squad list */}
          <div>
            <h2 className="mb-3">Optimal Squad</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {result.squad.map((p: any) => <PlayerCard key={p.id} player={p} />)}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
