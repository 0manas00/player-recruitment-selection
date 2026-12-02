const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchKPI() {
  const r = await fetch(`${API}/dashboard/kpi`);
  return r.json();
}

export async function fetchPlayers(params: Record<string, string | number> = {}) {
  const q = new URLSearchParams(params as Record<string, string>).toString();
  const r = await fetch(`${API}/players?${q}`);
  return r.json();
}

export async function fetchPlayer(id: number) {
  const r = await fetch(`${API}/players/${id}`);
  return r.json();
}

export async function fetchAnalysis(id: number) {
  const r = await fetch(`${API}/players/${id}/analysis`);
  return r.json();
}

export async function fetchDossier(id: number) {
  const r = await fetch(`${API}/players/${id}/dossier`);
  return r.json();
}

export async function nlSearch(query: string) {
  const r = await fetch(`${API}/search/nl`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });
  return r.json();
}

export async function fetchLookalike(playerName: string, topK = 3) {
  const r = await fetch(`${API}/lookalike`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ player_name: playerName, top_k: topK }),
  });
  return r.json();
}

export async function comparePlayers(ids: number[]) {
  const r = await fetch(`${API}/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ player_ids: ids }),
  });
  return r.json();
}

export async function budgetSimulate(budget_cr: number, squad_slots: number, required_roles?: Record<string, number>) {
  const r = await fetch(`${API}/simulate/budget`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ budget_cr, squad_slots, required_roles }),
  });
  return r.json();
}

export async function gapAnalysis(rosterIds: number[]) {
  const r = await fetch(`${API}/gap-analysis`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ roster_player_ids: rosterIds }),
  });
  return r.json();
}
