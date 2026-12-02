"use client";
import { useState } from "react";
import clsx from "clsx";
import PlayerDossierModal from "./PlayerDossierModal";

function riskBadge(score: number) {
  if (score <= 25) return <span className="risk-low">Low Risk</span>;
  if (score <= 55) return <span className="risk-mid">Medium Risk</span>;
  return <span className="risk-high">High Risk</span>;
}

function fitBar(score: number) {
  const pct = Math.min(100, Math.max(0, score));
  const color = pct >= 75 ? "bg-green-500" : pct >= 50 ? "bg-yellow-400" : "bg-red-400";
  return (
    <div className="w-full bg-carbon-border rounded-full h-1.5 mt-1">
      <div className={clsx("h-1.5 rounded-full transition-all", color)} style={{ width: `${pct}%` }} />
    </div>
  );
}

export default function PlayerCard({ player }: { player: any }) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <div
        className="card cursor-pointer hover:shadow-md transition-shadow space-y-2"
        onClick={() => setOpen(true)}
      >
        <div className="flex items-start justify-between">
          <div>
            <h3 className="font-semibold text-carbon-text leading-tight">{player.name}</h3>
            <p className="text-xs text-carbon-muted">{player.role} · {player.nationality}</p>
          </div>
          <span className="badge bg-carbon-surface text-carbon-muted text-xs">
            Age {player.age}
          </span>
        </div>

        {/* Fit Score */}
        <div>
          <div className="flex justify-between text-xs">
            <span className="text-carbon-muted">Fit Score</span>
            <span className="font-mono font-medium">{player.fit_score}%</span>
          </div>
          {fitBar(player.fit_score)}
        </div>

        {/* Key Stats */}
        <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
          {player.strike_rate && (
            <>
              <span className="text-carbon-muted">Strike Rate</span>
              <span className="font-mono">{player.strike_rate}</span>
            </>
          )}
          {player.economy_rate && (
            <>
              <span className="text-carbon-muted">Economy</span>
              <span className="font-mono">{player.economy_rate}</span>
            </>
          )}
          {player.batting_avg && (
            <>
              <span className="text-carbon-muted">Batting Avg</span>
              <span className="font-mono">{player.batting_avg}</span>
            </>
          )}
          {player.wickets > 0 && (
            <>
              <span className="text-carbon-muted">Wickets</span>
              <span className="font-mono">{player.wickets}</span>
            </>
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between pt-1 border-t border-carbon-border">
          {riskBadge(player.injury_risk_score)}
          <span className="text-xs text-carbon-muted">
            ₹{player.market_value_cr} cr &nbsp;·&nbsp;
            <span className="text-carbon-blue font-medium">ROI {player.roi_index}</span>
          </span>
        </div>
      </div>
      {open && <PlayerDossierModal playerId={player.id} onClose={() => setOpen(false)} />}
    </>
  );
}
