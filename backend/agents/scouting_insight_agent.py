"""
Agent 4 — Scouting Insight Agent
Uses IBM Granite instruct with grounding prompts to generate:
  • Executive-grade scouting dossiers (Pros / Cons / Tactical Fit)
  • Head-to-Head AI verdicts
  • Squad Gap narrative summaries
"""

from __future__ import annotations
import textwrap
from typing import Dict, Any, List

from .watsonx_client import get_granite_model, GRANITE_INSTRUCT


DOSSIER_SYSTEM = textwrap.dedent("""\
    You are an elite T20 cricket scout with 20+ years at IPL franchises.
    Write concise, data-grounded scouting dossiers in professional English.
    Structure: Pros → Cons → Tactical Fit → Recommendation.
    Max 350 words. No hallucination — reference only the provided numbers.
""")

H2H_SYSTEM = textwrap.dedent("""\
    You are a neutral cricket analyst conducting a head-to-head evaluation.
    Compare the players across batting impact, bowling contribution, consistency,
    pressure performance, and value for money.
    Conclude with a clear recommendation. Max 250 words.
""")

GAP_SYSTEM = textwrap.dedent("""\
    You are a T20 squad composition expert. Given a list of squad gaps and
    suggested replacement players, produce a concise executive briefing (max 200 words)
    explaining the squad imbalance, priority acquisitions, and expected impact.
""")


class ScoutingInsightAgent:

    async def generate_dossier(
        self,
        player: Dict[str, Any],
        analysis: Dict[str, Any],
    ) -> str:
        model = get_granite_model(max_new_tokens=600, temperature=0.4)
        docs  = player.get("documents", [])
        report_snippet = docs[0]["content"][:600] if docs else "No scouting report available."

        prompt = f"""\
<|system|>
{DOSSIER_SYSTEM}
<|user|>
Player: {player['name']} | Age: {player['age']} | Role: {player['role']} | Nationality: {player['nationality']}
Market Value: ₹{player['market_value_cr']} cr | Current Team: {player.get('current_ipl_team') or 'Unsigned'}

--- PERFORMANCE METRICS ---
Composite Score: {analysis.get('overall_composite_score')}
Attacking Impact: {analysis.get('attacking_impact_score')}
Defensive Contribution: {analysis.get('defensive_contribution_score')}
Consistency Score: {analysis.get('consistency_score')}
Pressure Performance: {analysis.get('pressure_performance_score')}
Injury Risk Score: {analysis.get('injury_risk_longevity_score')} (higher = riskier)
Value Tier: {analysis.get('value_tier')}
Peak Phase: {analysis.get('peak_phase')}
One-line Verdict: {analysis.get('one_line_verdict')}

--- SCOUTING REPORT (excerpt) ---
{report_snippet}

Write the executive scouting dossier now.
<|assistant|>"""
        return model.generate_text(prompt=prompt).strip()

    async def head_to_head_verdict(self, players: List[Dict[str, Any]]) -> str:
        model = get_granite_model(max_new_tokens=500, temperature=0.35)
        player_blocks = "\n\n".join(
            f"Player {i+1}: {p['name']} | Role: {p['role']} | Age: {p['age']}\n"
            f"  Fit Score: {p.get('fit_score')} | Market Value: ₹{p.get('market_value_cr')} cr\n"
            f"  Strike Rate: {p.get('strike_rate')} | Batting Avg: {p.get('batting_avg')}\n"
            f"  Economy: {p.get('economy_rate')} | Wickets: {p.get('wickets')}\n"
            f"  Consistency: {p.get('consistency_rating')} | Pressure Index: {p.get('pressure_index')}\n"
            f"  Injury Risk: {p.get('injury_risk_score')} | Availability: {p.get('availability_pct')}%"
            for i, p in enumerate(players)
        )
        prompt = f"""\
<|system|>
{H2H_SYSTEM}
<|user|>
Compare the following T20 players:

{player_blocks}

Provide a head-to-head analysis and a clear verdict on who is the better signing and why.
<|assistant|>"""
        return model.generate_text(prompt=prompt).strip()

    async def gap_summary(
        self,
        gaps: List[Dict[str, Any]],
        suggestions: List[Dict[str, Any]],
    ) -> str:
        model = get_granite_model(max_new_tokens=400, temperature=0.35)
        gaps_text = "\n".join(
            f"- {g.get('gap_type')}: {g.get('description') or g.get('role')} (Severity: {g.get('severity')})"
            for g in gaps
        )
        sugg_text = "\n".join(
            f"- Fill '{s['gap'].get('description') or s['gap'].get('role')}' with: "
            f"{', '.join(p['name'] for p in s['recommended_players'][:2])}"
            for s in suggestions
        )
        prompt = f"""\
<|system|>
{GAP_SYSTEM}
<|user|>
Squad Gaps Identified:
{gaps_text}

Suggested Recruits:
{sugg_text}

Write the executive squad gap briefing.
<|assistant|>"""
        return model.generate_text(prompt=prompt).strip()
