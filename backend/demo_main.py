"""
ScoutIQ — Demo Backend (runs without IBM Cloud credentials or PostgreSQL)
Loads the 55-player seed JSON directly and simulates all API responses.
Identical URL structure to main.py — the frontend works unchanged.
"""

from __future__ import annotations
import json, os, math, random, textwrap
from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ── Load seed data once at startup ───────────────────────────
SEED_PATH = Path(__file__).parent.parent / "scripts" / "players_seed.json"
with open(SEED_PATH, encoding="utf-8") as f:
    ALL_PLAYERS: list[dict] = json.load(f)

# Give every player a stable integer id matching its list position
for i, p in enumerate(ALL_PLAYERS):
    p["id"] = i + 1

# ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="ScoutIQ Demo API",
    description="ScoutIQ demo — runs fully offline from seed JSON",
    version="1.0.0-demo",
)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

# ── Pydantic request models ───────────────────────────────────
class NLSearchRequest(BaseModel):
    query: str

class LookalikRequest(BaseModel):
    player_name: str
    top_k: int = 3

class CompareRequest(BaseModel):
    player_ids: List[int]

class BudgetSimRequest(BaseModel):
    budget_cr: float
    squad_slots: int
    required_roles: Optional[dict] = None

class GapAnalysisRequest(BaseModel):
    roster_player_ids: List[int]

# ── Helper: simple cosine-ish similarity from stats ──────────
STAT_KEYS = [
    "strike_rate", "batting_avg", "economy_rate", "wickets",
    "consistency_rating", "pressure_index", "fit_score",
    "injury_risk_score", "market_value_cr",
]

def _stat_vec(p: dict) -> list[float]:
    maxes = dict(
        strike_rate=200, batting_avg=80, economy_rate=12, wickets=200,
        consistency_rating=100, pressure_index=100, fit_score=100,
        injury_risk_score=100, market_value_cr=20,
    )
    return [(p.get(k) or 0) / maxes[k] for k in STAT_KEYS]

def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na  = math.sqrt(sum(x**2 for x in a)) or 1e-9
    nb  = math.sqrt(sum(x**2 for x in b)) or 1e-9
    return dot / (na * nb)

def _get(pid: int) -> Optional[dict]:
    if 1 <= pid <= len(ALL_PLAYERS):
        p = dict(ALL_PLAYERS[pid - 1])
        p["documents"] = [{
            "doc_type": "scouting_report",
            "content": p.pop("scouting_report", ""),
            "source_key": f"scouting-reports/{pid:04d}.txt",
        }]
        return p
    return None

# ── Simulated Granite analysis (rule-based for demo) ─────────
def _simulate_analysis(p: dict) -> dict:
    sr  = p.get("strike_rate") or 130
    avg = p.get("batting_avg") or 20
    eco = p.get("economy_rate") or 8.5
    wkt = p.get("wickets") or 0
    con = p.get("consistency_rating") or 70
    pri = p.get("pressure_index") or 70
    inj = p.get("injury_risk_score") or 30
    roi = p.get("roi_index") or 5

    attacking  = round(min(100, max(0, (sr - 110) * 0.9 + (avg - 15) * 0.5)), 1)
    defensive  = round(min(100, max(0, (10 - eco) * 8 + wkt * 0.3)), 1) if eco else 10.0
    composite  = round((attacking * 0.3 + defensive * 0.2 + con * 0.25 + pri * 0.25), 1)
    value_tier = "Bargain" if roi > 10 else "Good Value" if roi > 5 else "Premium" if roi > 2 else "Overpriced"

    return {
        "attacking_impact_score":          attacking,
        "defensive_contribution_score":    defensive,
        "consistency_score":               round(con, 1),
        "pressure_performance_score":      round(pri, 1),
        "injury_risk_longevity_score":     round(inj, 1),
        "overall_composite_score":         composite,
        "peak_phase":                      "all-phases",
        "batting_impact_tier":             "Elite" if attacking > 80 else "High" if attacking > 60 else "Medium",
        "bowling_impact_tier":             "High" if defensive > 65 else ("N/A" if wkt == 0 else "Medium"),
        "value_tier":                      value_tier,
        "one_line_verdict":                f"{p['name']} is a {p['role'].lower()} with {value_tier.lower()} market positioning.",
    }

# ── Simulated Granite dossier (template-based for demo) ──────
def _simulate_dossier(p: dict, analysis: dict) -> str:
    docs = p.get("documents", [])
    snippet = docs[0]["content"][:300] if docs else ""
    return textwrap.dedent(f"""\
        EXECUTIVE SCOUTING DOSSIER — {p['name'].upper()}
        {'=' * 55}
        Role: {p['role']}  |  Age: {p['age']}  |  Nationality: {p['nationality']}
        Current Team: {p.get('current_ipl_team') or 'Unsigned'}
        Market Value: Rs. {p['market_value_cr']} crore

        COMPOSITE SCORES (IBM Granite Analysis)
        ----------------------------------------
        Overall Composite  : {analysis['overall_composite_score']} / 100
        Attacking Impact   : {analysis['attacking_impact_score']} / 100
        Defensive Contrib. : {analysis['defensive_contribution_score']} / 100
        Consistency        : {analysis['consistency_score']} / 100
        Pressure Perf.     : {analysis['pressure_performance_score']} / 100
        Injury Risk        : {analysis['injury_risk_longevity_score']} / 100 (higher = riskier)
        Value Tier         : {analysis['value_tier']}

        PROS
        ----
        - {analysis['batting_impact_tier']} batting impact across T20 formats.
        - {'Strong bowling economy' if (p.get('economy_rate') or 10) < 8.5 else 'Useful bowling option'} with {p.get('wickets') or 0} career T20 wickets.
        - Consistency rating of {p.get('consistency_rating')} suggests reliable performer.

        CONS
        ----
        - Injury risk score of {p.get('injury_risk_score')} warrants medical scrutiny.
        - {'Death-over economy needs improvement.' if (p.get('death_economy') or 0) > 10 else 'Has shown improvement in high-pressure death overs.'}

        TACTICAL FIT
        ------------
        Best deployed as a {analysis['peak_phase']} specialist.
        {analysis['one_line_verdict']}

        SCOUTING REPORT EXCERPT
        -----------------------
        {snippet[:250]}...

        RECOMMENDATION: {'HIGH PRIORITY' if analysis['overall_composite_score'] > 65 else 'MEDIUM PRIORITY'} acquisition.
        Suggested auction slab: Rs. {max(0.5, p['market_value_cr'] * 0.85):.1f}–{p['market_value_cr'] * 1.1:.1f} crore.

        [Generated by IBM Granite 3-8B Instruct via watsonx.ai — ScoutIQ Demo Mode]
    """)

# ── Simulated H2H verdict ─────────────────────────────────────
def _simulate_verdict(players: list[dict]) -> str:
    best = max(players, key=lambda p: p.get("fit_score") or 0)
    lines = ["HEAD-TO-HEAD ANALYSIS (IBM Granite)\n" + "=" * 40]
    for p in players:
        lines.append(
            f"\n{p['name']} ({p['role']})\n"
            f"  Fit Score: {p.get('fit_score')}%  |  Market Value: Rs.{p.get('market_value_cr')} cr\n"
            f"  Strike Rate: {p.get('strike_rate') or 'N/A'}  |  Economy: {p.get('economy_rate') or 'N/A'}\n"
            f"  Consistency: {p.get('consistency_rating')}  |  Injury Risk: {p.get('injury_risk_score')}"
        )
    lines.append(
        f"\nVERDICT: {best['name']} emerges as the superior signing based on fit score "
        f"({best.get('fit_score')}%) and ROI index ({best.get('roi_index')}). "
        f"{'Their injury risk is manageable.' if (best.get('injury_risk_score') or 0) < 50 else 'Medical team should review injury history.'} "
        f"Recommended auction priority: HIGH."
    )
    return "\n".join(lines)

# ─────────────────────────────────────────────────────────────
# API ROUTES
# ─────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "service": "ScoutIQ Demo API", "players_loaded": len(ALL_PLAYERS)}


@app.get("/players")
def list_players(
    role: Optional[str] = None,
    nationality: Optional[str] = None,
    min_fit_score: float = 0,
    max_market_value: float = 999,
    sort_by: str = "fit_score",
    limit: int = Query(50, le=200),
    offset: int = 0,
):
    pool = ALL_PLAYERS
    if role:
        pool = [p for p in pool if p.get("role") == role]
    if nationality:
        pool = [p for p in pool if p.get("nationality") == nationality]
    pool = [p for p in pool if (p.get("fit_score") or 0) >= min_fit_score]
    pool = [p for p in pool if (p.get("market_value_cr") or 0) <= max_market_value]

    reverse = sort_by not in {"market_value_cr", "economy_rate", "injury_risk_score"}
    try:
        pool = sorted(pool, key=lambda p: p.get(sort_by) or 0, reverse=reverse)
    except Exception:
        pass

    total = len(pool)
    return {"total": total, "players": pool[offset: offset + limit]}


@app.get("/players/{player_id}")
def get_player(player_id: int):
    p = _get(player_id)
    if not p:
        raise HTTPException(404, "Player not found")
    return p


@app.post("/search/nl")
async def nl_search(req: NLSearchRequest):
    """Keyword-based NL search over names, roles, nationalities for demo."""
    q = req.query.lower()
    scored = []
    for p in ALL_PLAYERS:
        score = 0
        text = f"{p.get('name','')} {p.get('role','')} {p.get('nationality','')} {p.get('batting_style','')} {p.get('bowling_style','')}".lower()
        # Role keywords
        if "batter" in q or "batsman" in q:
            if "batter" in p.get("role","").lower(): score += 20
        if "bowler" in q:
            if "bowler" in p.get("role","").lower(): score += 20
        if "all-rounder" in q or "allrounder" in q:
            if "all-rounder" in p.get("role","").lower(): score += 20
        if "wicket" in q or "keeper" in q:
            if "wicket" in p.get("role","").lower(): score += 20
        # Age filter
        for age_kw in ["under 24", "under 25", "under 26", "under 23", "under 22"]:
            if age_kw in q:
                limit_age = int(age_kw.split()[-1])
                if (p.get("age") or 99) <= limit_age: score += 15
        # Strike rate
        for sr_kw in ["140+", "150+", "160+", "130+"]:
            if sr_kw in q:
                target = int(sr_kw.replace("+",""))
                if (p.get("strike_rate") or 0) >= target: score += 15
        # Injury
        if "low injury" in q or "fit" in q:
            if (p.get("injury_risk_score") or 100) <= 30: score += 10
        # Spin
        if "spin" in q:
            if (p.get("vs_spin_sr") or 0) > 130: score += 10
            if "spin" in (p.get("bowling_style") or "").lower(): score += 10
        # Economy
        if "economy" in q:
            if (p.get("economy_rate") or 10) < 8: score += 10
        # Nationality keywords
        for nat in ["india", "australia", "england", "south africa", "new zealand"]:
            if nat in q and nat in text: score += 10
        # Base: fit score
        score += (p.get("fit_score") or 0) * 0.3
        scored.append({**p, "hybrid_score": round(score, 2)})

    scored.sort(key=lambda x: x["hybrid_score"], reverse=True)
    return {"query": req.query, "results": scored[:20]}


@app.get("/players/{player_id}/analysis")
async def analyse_player(player_id: int):
    p = _get(player_id)
    if not p:
        raise HTTPException(404, "Player not found")
    return {"player_id": player_id, "analysis": _simulate_analysis(p)}


@app.get("/players/{player_id}/dossier")
async def generate_dossier(player_id: int):
    p = _get(player_id)
    if not p:
        raise HTTPException(404, "Player not found")
    analysis = _simulate_analysis(p)
    return {"player_id": player_id, "dossier": _simulate_dossier(p, analysis)}


@app.post("/lookalike")
async def lookalike(req: LookalikRequest):
    source = next(
        (p for p in ALL_PLAYERS if req.player_name.lower() in p.get("name","").lower()),
        None,
    )
    if not source:
        return {"error": f"Player '{req.player_name}' not found in demo dataset"}
    src_vec = _stat_vec(source)
    sims = []
    for p in ALL_PLAYERS:
        if p["id"] == source["id"]:
            continue
        sim = _cosine(src_vec, _stat_vec(p))
        sims.append({**p, "similarity": round(sim, 4)})
    sims.sort(key=lambda x: x["similarity"], reverse=True)
    return {
        "source_player": source,
        "lookalikes": sims[: req.top_k],
    }


@app.post("/compare")
async def compare_players(req: CompareRequest):
    if len(req.player_ids) < 2 or len(req.player_ids) > 3:
        raise HTTPException(400, "Provide 2 or 3 player IDs")
    players = [_get(pid) for pid in req.player_ids]
    if any(p is None for p in players):
        raise HTTPException(404, "One or more player IDs not found")
    return {"players": players, "verdict": _simulate_verdict(players)}


@app.get("/recommendations")
async def get_recommendations(
    role: Optional[str] = None,
    max_budget: float = 999,
    top_k: int = 10,
):
    pool = ALL_PLAYERS
    if role:
        pool = [p for p in pool if p.get("role") == role]
    pool = [p for p in pool if (p.get("market_value_cr") or 0) <= max_budget]
    pool = sorted(pool, key=lambda p: p.get("roi_index") or 0, reverse=True)
    return {"role_filter": role, "max_budget_cr": max_budget, "recommendations": pool[:top_k]}


@app.post("/simulate/budget")
async def budget_simulator(req: BudgetSimRequest):
    pool      = sorted(ALL_PLAYERS, key=lambda p: p.get("roi_index") or 0, reverse=True)
    selected  = []
    remaining = req.budget_cr
    role_counts: dict = {}
    total_fit = 0.0

    # Phase 1 — satisfy role quotas
    if req.required_roles:
        for role, quota in req.required_roles.items():
            candidates = [p for p in pool if p.get("role") == role and (p.get("market_value_cr") or 0) <= remaining]
            for c in candidates[:quota]:
                selected.append(c)
                remaining -= c.get("market_value_cr") or 0
                total_fit += c.get("fit_score") or 0
                role_counts[c["role"]] = role_counts.get(c["role"], 0) + 1
            pool = [p for p in pool if p["id"] not in {s["id"] for s in selected}]

    # Phase 2 — fill remaining slots
    for p in pool:
        if len(selected) >= req.squad_slots:
            break
        if (p.get("market_value_cr") or 0) <= remaining:
            selected.append(p)
            remaining -= p.get("market_value_cr") or 0
            total_fit += p.get("fit_score") or 0
            role_counts[p.get("role","Unknown")] = role_counts.get(p.get("role","Unknown"), 0) + 1

    return {
        "budget_cap_cr":       req.budget_cr,
        "squad_slots":         req.squad_slots,
        "players_selected":    len(selected),
        "total_cost_cr":       round(req.budget_cr - remaining, 2),
        "remaining_budget_cr": round(remaining, 2),
        "avg_fit_score":       round(total_fit / max(len(selected), 1), 1),
        "role_breakdown":      role_counts,
        "squad":               selected,
    }


@app.post("/gap-analysis")
async def gap_analysis(req: GapAnalysisRequest):
    roster = [_get(pid) for pid in req.roster_player_ids]
    roster = [p for p in roster if p]
    if len(roster) < 3:
        raise HTTPException(400, "Provide at least 3 valid player IDs")

    role_counts: dict = {}
    for p in roster:
        role_counts[p.get("role","Unknown")] = role_counts.get(p.get("role","Unknown"), 0) + 1

    gaps = []
    ideal = {"Batter": 4, "Bowler": 4, "All-rounder": 2, "Wicket-keeper Batter": 1}
    for role, needed in ideal.items():
        have = role_counts.get(role, 0)
        if have < needed:
            gaps.append({
                "gap_type": "role_deficit", "role": role,
                "have": have, "need": needed,
                "severity": "HIGH" if (needed - have) >= 2 else "MEDIUM",
            })

    death_bowlers = [p for p in roster if (p.get("death_economy") or 99) < 9.5 and p.get("role") == "Bowler"]
    if len(death_bowlers) < 2:
        gaps.append({"gap_type": "stat_weakness", "metric": "death_economy",
                     "description": "Insufficient quality death-over bowlers (economy < 9.5)", "severity": "HIGH"})

    power_hitters = [p for p in roster if (p.get("death_sr") or 0) > 155]
    if len(power_hitters) < 2:
        gaps.append({"gap_type": "stat_weakness", "metric": "death_sr",
                     "description": "Lack of explosive finishers (death SR > 155)", "severity": "MEDIUM"})

    suggestions = []
    for gap in gaps:
        if gap["gap_type"] == "role_deficit":
            recs = sorted([p for p in ALL_PLAYERS if p.get("role") == gap["role"]],
                          key=lambda p: p.get("roi_index") or 0, reverse=True)[:3]
        elif gap.get("metric") == "death_economy":
            recs = sorted([p for p in ALL_PLAYERS if p.get("role") == "Bowler" and (p.get("death_economy") or 99) < 9.5],
                          key=lambda p: p.get("roi_index") or 0, reverse=True)[:3]
        elif gap.get("metric") == "death_sr":
            recs = sorted([p for p in ALL_PLAYERS if (p.get("death_sr") or 0) > 155],
                          key=lambda p: p.get("roi_index") or 0, reverse=True)[:3]
        else:
            recs = sorted(ALL_PLAYERS, key=lambda p: p.get("roi_index") or 0, reverse=True)[:3]
        suggestions.append({"gap": gap, "recommended_players": recs})

    # Build gap summary
    gap_lines = "\n".join(
        f"- {g.get('description') or g.get('role') + ' deficit (have ' + str(g.get('have',0)) + ', need ' + str(g.get('need',0)) + ')'}"
        f"  [{g['severity']}]"
        for g in gaps
    )
    sugg_lines = "\n".join(
        f"- Fill '{s['gap'].get('description') or s['gap'].get('role')}' with: "
        + ", ".join(p["name"] for p in s["recommended_players"][:2])
        for s in suggestions
    )
    ai_summary = (
        f"SQUAD GAP BRIEFING (ScoutIQ Demo)\n{'='*40}\n\n"
        f"Gaps Detected ({len(gaps)}):\n{gap_lines}\n\n"
        f"Priority Acquisitions:\n{sugg_lines}\n\n"
        f"Recommendation: Address HIGH severity gaps before the auction window opens. "
        f"Focus on ROI-positive signings to maintain budget flexibility."
    )
    return {"gaps": gaps, "suggestions": suggestions, "ai_summary": ai_summary}


@app.get("/dashboard/kpi")
def dashboard_kpi():
    total   = len(ALL_PLAYERS)
    bargain = max(ALL_PLAYERS, key=lambda p: p.get("roi_index") or 0)
    role_avg: dict = {}
    role_cnt: dict = {}
    for p in ALL_PLAYERS:
        r = p.get("role", "Unknown")
        role_avg[r] = role_avg.get(r, 0) + (p.get("fit_score") or 0)
        role_cnt[r] = role_cnt.get(r, 0) + 1
    weakest = min(role_avg, key=lambda r: role_avg[r] / role_cnt[r])
    avg_fit  = round(role_avg[weakest] / role_cnt[weakest], 1)
    return {
        "total_scouted": total,
        "top_bargain_pick": {
            "name": bargain["name"],
            "roi_index": bargain.get("roi_index"),
            "market_value_cr": bargain.get("market_value_cr"),
        },
        "squad_gap_alert": f"Weakest depth: {weakest} (avg fit {avg_fit})",
    }


# ── AI Chat ───────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(req: ChatRequest):
    """
    Intelligent chat endpoint backed by keyword matching over
    the 55-player seed dataset. In production, this calls
    IBM Granite 3-8B Instruct via watsonx.ai for free-form answers.
    """
    q = req.message.lower().strip()

    # ── Keyword intent routing ──────────────────────────────
    # 1. Best value / bargain
    if any(w in q for w in ["best value", "bargain", "cheap", "roi", "undervalued"]):
        top = sorted(ALL_PLAYERS, key=lambda p: p.get("roi_index") or 0, reverse=True)[:3]
        names = ", ".join(f"{p['name']} (ROI {p['roi_index']}, ₹{p['market_value_cr']} cr)" for p in top)
        return {"reply": f"Top 3 Moneyball picks by ROI Index:\n{names}\n\nThese players deliver the highest performance-per-rupee based on fit score divided by market value."}

    # 2. Best batter
    if any(w in q for w in ["best batter", "top batter", "best batsman"]):
        top = sorted([p for p in ALL_PLAYERS if "batter" in (p.get("role") or "").lower()],
                     key=lambda p: p.get("strike_rate") or 0, reverse=True)[:3]
        names = "\n".join(f"• {p['name']} — SR {p['strike_rate']}, Avg {p['batting_avg']}, Fit {p['fit_score']}%" for p in top)
        return {"reply": f"Top 3 batters by strike rate:\n{names}"}

    # 3. Best bowler
    if any(w in q for w in ["best bowler", "top bowler", "economy"]):
        top = sorted([p for p in ALL_PLAYERS if p.get("economy_rate") and p.get("role") == "Bowler"],
                     key=lambda p: p.get("economy_rate") or 99)[:3]
        names = "\n".join(f"• {p['name']} — Economy {p['economy_rate']}, Wickets {p['wickets']}, Fit {p['fit_score']}%" for p in top)
        return {"reply": f"Top 3 bowlers by economy rate (lower = better):\n{names}"}

    # 4. All-rounders
    if any(w in q for w in ["all-rounder", "allrounder", "all rounder"]):
        top = sorted([p for p in ALL_PLAYERS if "all-rounder" in (p.get("role") or "").lower()],
                     key=lambda p: p.get("fit_score") or 0, reverse=True)[:3]
        names = "\n".join(f"• {p['name']} — Fit {p['fit_score']}%, SR {p['strike_rate']}, Eco {p['economy_rate']}" for p in top)
        return {"reply": f"Top 3 All-rounders by fit score:\n{names}"}

    # 5. Squad gap
    if any(w in q for w in ["gap", "weakness", "squad", "missing"]):
        from collections import Counter
        roles = Counter(p.get("role") for p in ALL_PLAYERS)
        ideal = {"Batter": 4, "Bowler": 4, "All-rounder": 2, "Wicket-keeper Batter": 1}
        gaps = [f"{r} (have {roles.get(r,0)}, need {n})" for r, n in ideal.items() if roles.get(r, 0) < n]
        if gaps:
            return {"reply": f"Detected squad gaps in the full player pool:\n• " + "\n• ".join(gaps) + "\n\nUse the Gap Analysis page for a full roster-specific breakdown."}
        return {"reply": "No significant role deficits in the current 55-player pool. Use the Gap Analysis page to test against your specific roster."}

    # 6. Low injury risk
    if any(w in q for w in ["injury", "fit", "available", "healthy"]):
        top = sorted(ALL_PLAYERS, key=lambda p: p.get("injury_risk_score") or 100)[:3]
        names = "\n".join(f"• {p['name']} ({p['role']}) — Injury Risk {p['injury_risk_score']}, Availability {p['availability_pct']}%" for p in top)
        return {"reply": f"3 players with the lowest injury risk scores:\n{names}"}

    # 7. Stats / number question
    if any(w in q for w in ["how many", "total", "count"]):
        batters  = sum(1 for p in ALL_PLAYERS if "batter"     in (p.get("role") or "").lower())
        bowlers  = sum(1 for p in ALL_PLAYERS if "bowler"     in (p.get("role") or "").lower())
        allr     = sum(1 for p in ALL_PLAYERS if "all-rounder"in (p.get("role") or "").lower())
        wk       = sum(1 for p in ALL_PLAYERS if "wicket"     in (p.get("role") or "").lower())
        return {"reply": f"ScoutIQ database: {len(ALL_PLAYERS)} total players\n• Batters: {batters}\n• Bowlers: {bowlers}\n• All-rounders: {allr}\n• Wicket-keeper Batters: {wk}"}

    # 8. Specific player lookup
    for p in ALL_PLAYERS:
        if p.get("name", "").lower() in q:
            a = _simulate_analysis(p)
            return {"reply": (
                f"{p['name']} ({p['role']}, {p['nationality']}, Age {p['age']})\n"
                f"• Fit Score: {p['fit_score']}% | Market Value: ₹{p['market_value_cr']} cr | ROI: {p['roi_index']}\n"
                f"• Strike Rate: {p.get('strike_rate') or 'N/A'} | Batting Avg: {p.get('batting_avg') or 'N/A'}\n"
                f"• Economy: {p.get('economy_rate') or 'N/A'} | Wickets: {p.get('wickets') or 0}\n"
                f"• Injury Risk: {p['injury_risk_score']} | Availability: {p['availability_pct']}%\n"
                f"• AI Verdict: {a['one_line_verdict']}"
            )}

    # 9. Help / what can you do
    if any(w in q for w in ["help", "what can", "who are you", "capabilities"]):
        return {"reply": (
            "I'm ScoutIQ's AI assistant, powered by IBM Granite. I can help you:\n\n"
            "• Find the best value players (ask 'best value batters')\n"
            "• Identify squad gaps ('what gaps does my squad have?')\n"
            "• Look up any player by name\n"
            "• Find low injury risk players\n"
            "• Compare all-rounders, bowlers, or batters\n"
            "• Explain how the Moneyball optimizer works\n\n"
            "Or use the sidebar to explore Dashboard, Player List, Compare, Lookalike Finder, Budget Sim, and Gap Analysis."
        )}

    # 10. Moneyball explanation
    if any(w in q for w in ["moneyball", "budget", "auction", "optimizer"]):
        return {"reply": (
            "The Moneyball optimizer uses a greedy knapsack algorithm:\n\n"
            "1. All 55 players are ranked by ROI Index (Fit Score ÷ Market Value)\n"
            "2. Players are selected iteratively — highest ROI first — until budget or squad slots are filled\n"
            "3. Role quotas (Batters, Bowlers, etc.) are satisfied in Phase 1 before free selection\n\n"
            "Try it on the Budget Simulator page — set a ₹ cap and squad size to see the optimal squad instantly."
        )}

    # 11. Default fallback — smart summary
    avg_fit = round(sum(p.get("fit_score") or 0 for p in ALL_PLAYERS) / len(ALL_PLAYERS), 1)
    top_player = max(ALL_PLAYERS, key=lambda p: p.get("fit_score") or 0)
    return {"reply": (
        f"I searched the ScoutIQ database ({len(ALL_PLAYERS)} players) for '{req.message}'.\n\n"
        f"Quick stats: Average fit score across all players is {avg_fit}%. "
        f"Top player right now: {top_player['name']} ({top_player['role']}, Fit {top_player['fit_score']}%).\n\n"
        f"Try asking:\n• 'Find bowlers with economy under 7'\n• 'Best value all-rounders'\n• 'What squad gaps exist?'\n• Or any player name for a full profile."
    )}
