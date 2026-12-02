"use client";
import { useState } from "react";
import { fetchLookalike } from "@/lib/api";
import PlayerCard from "@/components/PlayerCard";

export default function LookalikePage() {
  const [name,    setName]    = useState("");
  const [result,  setResult]  = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error,   setError]   = useState("");

  async function run(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim()) return;
    setLoading(true);
    setError("");
    const data = await fetchLookalike(name, 3);
    if (data.error) setError(data.error);
    else setResult(data);
    setLoading(false);
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1>Lookalike Player Finder</h1>
        <p className="text-carbon-muted text-sm mt-1">
          Enter any player's name to find the top 3 statistical and stylistic replacements
          using cosine similarity on IBM Slate embeddings.
        </p>
      </div>

      <form onSubmit={run} className="card flex gap-2">
        <input
          className="input flex-1"
          value={name}
          onChange={e => setName(e.target.value)}
          placeholder="e.g. Rohit Sharma, Jasprit Bumrah…"
        />
        <button className="btn-primary" disabled={loading}>
          {loading ? "Searching…" : "Find Lookalikes"}
        </button>
      </form>

      {error && <div className="card border-carbon-red border-l-4 text-sm text-red-700">{error}</div>}

      {result && (
        <>
          <div className="card bg-carbon-surface">
            <p className="text-xs text-carbon-muted mb-1">Source Player</p>
            <p className="font-semibold">{result.source_player.name}</p>
            <p className="text-xs text-carbon-muted">
              {result.source_player.role} · {result.source_player.nationality} ·
              Fit {result.source_player.fit_score}% · ₹{result.source_player.market_value_cr} cr
            </p>
          </div>

          <h2>Top {result.lookalikes.length} Lookalikes</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {result.lookalikes.map((p: any, i: number) => (
              <div key={p.id} className="relative">
                <span className="absolute -top-2 -left-2 bg-carbon-blue text-white text-xs rounded-full w-6 h-6 flex items-center justify-center font-bold z-10">
                  #{i + 1}
                </span>
                <PlayerCard player={p} />
                <p className="text-xs text-carbon-muted mt-1 text-center">
                  Similarity: {((p.similarity || 0) * 100).toFixed(1)}%
                </p>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
