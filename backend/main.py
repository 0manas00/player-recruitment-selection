"""
ScoutIQ — FastAPI Backend
IBM watsonx.ai · IBM Granite · pgvector Hybrid RAG · 4-Agent Orchestration
"""

from __future__ import annotations
import os, json, textwrap
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import psycopg2, psycopg2.extras

from agents.player_data_agent      import PlayerDataAgent
from agents.performance_agent      import PerformanceAgent
from agents.recommendation_agent   import RecommendationAgent
from agents.scouting_insight_agent import ScoutingInsightAgent

# ──────────────────────────────────────────────────────
app = FastAPI(
    title="ScoutIQ API",
    description="AI-powered T20/IPL player recruitment intelligence",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_URL = os.environ["IBM_CLOUD_DB_URL"]

def get_conn():
    return psycopg2.connect(DB_URL, cursor_factory=psycopg2.extras.RealDictCursor)

# ──────────────────────────────────────────────────────
# Pydantic models
# ──────────────────────────────────────────────────────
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
    required_roles: Optional[dict] = None   # {"Batter":3,"Bowler":4,"All-rounder":2}

class GapAnalysisRequest(BaseModel):
    roster_player_ids: List[int]

# ──────────────────────────────────────────────────────
# Health
# ──────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok", "service": "ScoutIQ API"}


# ──────────────────────────────────────────────────────
# 1. PLAYER DATA — list / search / detail
# ──────────────────────────────────────────────────────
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
    """Return filtered + sorted player list (structured query)."""
    agent = PlayerDataAgent()
    return agent.list_players(
        role=role,
        nationality=nationality,
        min_fit_score=min_fit_score,
        max_market_value=max_market_value,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


@app.get("/players/{player_id}")
def get_player(player_id: int):
    """Full player profile including scouting report."""
    agent = PlayerDataAgent()
    player = agent.get_player(player_id)
    if not player:
        raise HTTPException(404, "Player not found")
    return player


# ──────────────────────────────────────────────────────
# 2. NATURAL LANGUAGE SEARCH (Granite NL→SQL + Vector)
# ──────────────────────────────────────────────────────
@app.post("/search/nl")
async def nl_search(req: NLSearchRequest):
    """
    IBM Granite translates the natural language query into a hybrid
    SQL + pgvector semantic search, then returns ranked results.
    """
    agent = PlayerDataAgent()
    results = await agent.nl_hybrid_search(req.query)
    return {"query": req.query, "results": results}


# ──────────────────────────────────────────────────────
# 3. PERFORMANCE ANALYSIS (Granite Reasoning)
# ──────────────────────────────────────────────────────
@app.get("/players/{player_id}/analysis")
async def analyse_player(player_id: int):
    """Compute composite performance scores via IBM Granite reasoning agent."""
    data_agent = PlayerDataAgent()
    player = data_agent.get_player(player_id)
    if not player:
        raise HTTPException(404, "Player not found")
    agent = PerformanceAgent()
    analysis = await agent.analyse(player)
    return {"player_id": player_id, "analysis": analysis}


# ──────────────────────────────────────────────────────
# 4. RECRUITMENT RECOMMENDATIONS
# ──────────────────────────────────────────────────────
@app.get("/recommendations")
async def get_recommendations(
    role: Optional[str] = None,
    max_budget: float = 999,
    top_k: int = 10,
):
    """Top-N recommended players based on fit score + ROI."""
    agent = RecommendationAgent()
    return await agent.recommend(role=role, max_budget=max_budget, top_k=top_k)


# ──────────────────────────────────────────────────────
# 5. SCOUTING DOSSIER (Granite Generation)
# ──────────────────────────────────────────────────────
@app.get("/players/{player_id}/dossier")
async def generate_dossier(player_id: int):
    """Generate an executive-grade scouting dossier via IBM Granite instruct."""
    data_agent = PlayerDataAgent()
    player = data_agent.get_player(player_id)
    if not player:
        raise HTTPException(404, "Player not found")
    perf_agent = PerformanceAgent()
    analysis   = await perf_agent.analyse(player)
    scout_agent = ScoutingInsightAgent()
    dossier    = await scout_agent.generate_dossier(player, analysis)
    return {"player_id": player_id, "dossier": dossier}


# ──────────────────────────────────────────────────────
# 6. LOOKALIKE FINDER (cosine similarity on embeddings)
# ──────────────────────────────────────────────────────
@app.post("/lookalike")
async def lookalike(req: LookalikRequest):
    """Find top-K statistically similar players using pgvector cosine similarity."""
    agent = PlayerDataAgent()
    return await agent.find_lookalikes(req.player_name, req.top_k)


# ──────────────────────────────────────────────────────
# 7. HEAD-TO-HEAD COMPARISON
# ──────────────────────────────────────────────────────
@app.post("/compare")
async def compare_players(req: CompareRequest):
    """Side-by-side multi-axis comparison + AI verdict."""
    if len(req.player_ids) < 2 or len(req.player_ids) > 3:
        raise HTTPException(400, "Provide 2 or 3 player IDs for comparison")
    data_agent = PlayerDataAgent()
    players    = [data_agent.get_player(pid) for pid in req.player_ids]
    if any(p is None for p in players):
        raise HTTPException(404, "One or more player IDs not found")
    scout_agent = ScoutingInsightAgent()
    verdict    = await scout_agent.head_to_head_verdict(players)
    return {"players": players, "verdict": verdict}


# ──────────────────────────────────────────────────────
# 8. BUDGET / AUCTION SIMULATOR (Moneyball ROI)
# ──────────────────────────────────────────────────────
@app.post("/simulate/budget")
async def budget_simulator(req: BudgetSimRequest):
    """
    Moneyball optimizer: maximize total team fit score within budget cap
    using a greedy knapsack over ROI-ranked players.
    """
    agent = RecommendationAgent()
    return await agent.budget_optimize(
        budget_cr=req.budget_cr,
        squad_slots=req.squad_slots,
        required_roles=req.required_roles,
    )


# ──────────────────────────────────────────────────────
# 9. SQUAD GAP ANALYSIS
# ──────────────────────────────────────────────────────
@app.post("/gap-analysis")
async def gap_analysis(req: GapAnalysisRequest):
    """
    Analyse an existing roster for statistical weak spots and
    auto-recommend players to fill detected gaps.
    """
    data_agent = PlayerDataAgent()
    roster = [data_agent.get_player(pid) for pid in req.roster_player_ids]
    roster = [p for p in roster if p]
    if len(roster) < 3:
        raise HTTPException(400, "Provide at least 3 valid player IDs for gap analysis")
    rec_agent   = RecommendationAgent()
    scout_agent = ScoutingInsightAgent()
    gaps        = rec_agent.detect_gaps(roster)
    suggestions = await rec_agent.fill_gaps(gaps)
    summary     = await scout_agent.gap_summary(gaps, suggestions)
    return {"gaps": gaps, "suggestions": suggestions, "ai_summary": summary}


# ──────────────────────────────────────────────────────
# KPI summary for dashboard
# ──────────────────────────────────────────────────────
@app.get("/dashboard/kpi")
def dashboard_kpi():
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS total FROM players")
        total = cur.fetchone()["total"]
        cur.execute("SELECT name, roi_index, fit_score, market_value_cr FROM players ORDER BY roi_index DESC LIMIT 1")
        bargain = cur.fetchone()
        cur.execute("""
            SELECT role, COUNT(*) as cnt, AVG(fit_score) as avg_fit
            FROM players GROUP BY role ORDER BY avg_fit ASC LIMIT 1
        """)
        weakest_role = cur.fetchone()
    return {
        "total_scouted": total,
        "top_bargain_pick": dict(bargain) if bargain else None,
        "squad_gap_alert": f"Weakest depth: {weakest_role['role']} (avg fit {weakest_role['avg_fit']:.1f})" if weakest_role else None,
    }
