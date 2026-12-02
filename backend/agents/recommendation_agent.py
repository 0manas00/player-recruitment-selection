"""
Agent 3 — Recruitment Recommendation Agent
Responsibilities:
  • Top-N player recommendations based on fit score + ROI
  • Moneyball budget optimizer (greedy knapsack by ROI)
  • Squad Gap detector
  • Gap-fill suggestions
"""

from __future__ import annotations
import os
from typing import Optional, Dict, Any, List
import psycopg2, psycopg2.extras

DB_URL = os.environ["IBM_CLOUD_DB_URL"]


def _conn():
    return psycopg2.connect(DB_URL, cursor_factory=psycopg2.extras.RealDictCursor)


class RecommendationAgent:

    async def recommend(
        self,
        role: Optional[str] = None,
        max_budget: float = 999,
        top_k: int = 10,
    ) -> Dict[str, Any]:
        filters = ["market_value_cr <= %(budget)s"]
        params  = {"budget": max_budget}
        if role:
            filters.append("role = %(role)s")
            params["role"] = role

        where = "WHERE " + " AND ".join(filters)
        with _conn() as conn:
            cur = conn.cursor()
            cur.execute(
                f"SELECT * FROM players {where} ORDER BY roi_index DESC LIMIT %(k)s",
                {**params, "k": top_k},
            )
            players = [dict(r) for r in cur.fetchall()]
        return {"role_filter": role, "max_budget_cr": max_budget, "recommendations": players}

    async def budget_optimize(
        self,
        budget_cr: float,
        squad_slots: int,
        required_roles: Optional[Dict[str, int]] = None,
    ) -> Dict[str, Any]:
        """
        Greedy Moneyball knapsack:
        Sort all available players by ROI desc, pick greedily while
        satisfying role quotas and staying within budget cap.
        """
        with _conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM players ORDER BY roi_index DESC, fit_score DESC"
            )
            pool = [dict(r) for r in cur.fetchall()]

        selected: List[Dict] = []
        remaining_budget = budget_cr
        role_counts: Dict[str, int] = {}
        total_fit = 0.0

        # Phase 1: Satisfy role quotas first
        if required_roles:
            for role, quota in required_roles.items():
                candidates = [
                    p for p in pool
                    if p["role"] == role and p["market_value_cr"] <= remaining_budget
                ]
                for c in candidates[:quota]:
                    selected.append(c)
                    remaining_budget -= c["market_value_cr"]
                    total_fit += c.get("fit_score", 0)
                    role_counts[c["role"]] = role_counts.get(c["role"], 0) + 1
                pool = [p for p in pool if p["id"] not in {s["id"] for s in selected}]

        # Phase 2: Fill remaining slots with best ROI
        for p in pool:
            if len(selected) >= squad_slots:
                break
            if p["market_value_cr"] <= remaining_budget:
                selected.append(p)
                remaining_budget -= p["market_value_cr"]
                total_fit += p.get("fit_score", 0)
                role_counts[p["role"]] = role_counts.get(p["role"], 0) + 1

        return {
            "budget_cap_cr": budget_cr,
            "squad_slots": squad_slots,
            "players_selected": len(selected),
            "total_cost_cr": round(budget_cr - remaining_budget, 2),
            "remaining_budget_cr": round(remaining_budget, 2),
            "avg_fit_score": round(total_fit / max(len(selected), 1), 1),
            "role_breakdown": role_counts,
            "squad": selected,
        }

    def detect_gaps(self, roster: List[Dict]) -> List[Dict[str, Any]]:
        """Statistically analyse a roster and return a list of gap descriptors."""
        gaps = []
        # Role balance check
        role_counts: Dict[str, int] = {}
        for p in roster:
            role_counts[p.get("role", "Unknown")] = role_counts.get(p.get("role"), 0) + 1

        ideal = {"Batter": 4, "Bowler": 4, "All-rounder": 2, "Wicket-keeper Batter": 1}
        for role, needed in ideal.items():
            have = role_counts.get(role, 0)
            if have < needed:
                gaps.append({
                    "gap_type": "role_deficit",
                    "role": role,
                    "have": have,
                    "need": needed,
                    "severity": "HIGH" if (needed - have) >= 2 else "MEDIUM",
                })

        # Death bowling check
        death_bowlers = [
            p for p in roster
            if p.get("death_economy") and p["death_economy"] < 9.5 and p["role"] == "Bowler"
        ]
        if len(death_bowlers) < 2:
            gaps.append({
                "gap_type": "stat_weakness",
                "metric": "death_economy",
                "description": "Insufficient quality death-over bowlers (economy < 9.5)",
                "severity": "HIGH",
            })

        # Power-hitting check (SR > 155 in death)
        power_hitters = [
            p for p in roster
            if p.get("death_sr") and p["death_sr"] > 155
        ]
        if len(power_hitters) < 2:
            gaps.append({
                "gap_type": "stat_weakness",
                "metric": "death_sr",
                "description": "Lack of explosive finishers (death SR > 155)",
                "severity": "MEDIUM",
            })

        # Spin bowling check
        spin_bowlers = [
            p for p in roster
            if p.get("bowling_style") and "spin" in p.get("bowling_style", "").lower()
        ]
        if len(spin_bowlers) < 1:
            gaps.append({
                "gap_type": "bowling_style",
                "metric": "spin_coverage",
                "description": "No quality spin option in the roster",
                "severity": "MEDIUM",
            })

        return gaps

    async def fill_gaps(self, gaps: List[Dict]) -> List[Dict]:
        """For each gap, query the DB for the best matching player."""
        suggestions = []
        for gap in gaps:
            with _conn() as conn:
                cur = conn.cursor()
                if gap["gap_type"] == "role_deficit":
                    cur.execute(
                        "SELECT * FROM players WHERE role = %s ORDER BY roi_index DESC LIMIT 3",
                        (gap["role"],),
                    )
                elif gap.get("metric") == "death_economy":
                    cur.execute(
                        """SELECT * FROM players WHERE role = 'Bowler'
                           AND death_economy IS NOT NULL AND death_economy < 9.5
                           ORDER BY roi_index DESC LIMIT 3"""
                    )
                elif gap.get("metric") == "death_sr":
                    cur.execute(
                        """SELECT * FROM players WHERE death_sr IS NOT NULL AND death_sr > 155
                           ORDER BY roi_index DESC LIMIT 3"""
                    )
                else:
                    cur.execute(
                        "SELECT * FROM players ORDER BY roi_index DESC LIMIT 3"
                    )
                rows = [dict(r) for r in cur.fetchall()]
            suggestions.append({"gap": gap, "recommended_players": rows})
        return suggestions
