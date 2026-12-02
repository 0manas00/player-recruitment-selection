"""
Agent 2 — Performance Analysis Agent
Uses IBM Granite (reasoning) to evaluate raw stats and produce
composite scores: Attacking Impact, Defensive Contribution,
Consistency Rating, Pressure Performance, Injury Risk & Longevity.
"""

from __future__ import annotations
import json, textwrap
from typing import Dict, Any

from .watsonx_client import get_granite_model


class PerformanceAgent:
    """
    Evaluates a player dict and returns a structured analysis JSON.
    IBM Granite is prompted in a structured output mode.
    """

    _SYSTEM = textwrap.dedent("""\
        You are an expert T20/IPL cricket performance analyst with 20 years of experience.
        You receive raw player statistics and produce a JSON analysis object.
        Always respond with ONLY valid JSON — no markdown fences, no explanations.
        Your analysis must be grounded strictly in the provided numbers.
    """)

    async def analyse(self, player: Dict[str, Any]) -> Dict[str, Any]:
        model  = get_granite_model(max_new_tokens=800, temperature=0.2)
        prompt = self._build_prompt(player)
        raw    = model.generate_text(prompt=prompt)
        try:
            analysis = json.loads(raw.strip())
        except json.JSONDecodeError:
            # Fallback: rule-based scoring
            analysis = self._rule_based_analysis(player)
        return analysis

    def _build_prompt(self, p: Dict[str, Any]) -> str:
        stats_block = textwrap.dedent(f"""\
            Name: {p['name']}
            Role: {p['role']}
            Age: {p['age']}
            Matches: {p.get('matches', 'N/A')}
            Batting — Avg: {p.get('batting_avg')}, SR: {p.get('strike_rate')},
                      Powerplay SR: {p.get('powerplay_sr')}, Death SR: {p.get('death_sr')},
                      vs Spin SR: {p.get('vs_spin_sr')}, vs Pace SR: {p.get('vs_pace_sr')},
                      Fifties: {p.get('fifties')}, Hundreds: {p.get('hundreds')},
                      Dot ball %: {p.get('dot_ball_pct')}, Boundary %: {p.get('boundary_pct')}
            Bowling — Wickets: {p.get('wickets')}, Avg: {p.get('bowling_avg')},
                      Economy: {p.get('economy_rate')}, SR: {p.get('bowling_sr')},
                      Death economy: {p.get('death_economy')}, PP economy: {p.get('pp_economy')},
                      Dot ball bowling %: {p.get('dot_ball_bowling_pct')}
            Pressure Index: {p.get('pressure_index')}
            Consistency Rating: {p.get('consistency_rating')}
            Injury Risk Score: {p.get('injury_risk_score')}
            Injury Incidents (3yr): {p.get('injury_incidents_3yr')}
            Availability %: {p.get('availability_pct')}
            Market Value (₹ cr): {p.get('market_value_cr')}
            ROI Index: {p.get('roi_index')}
        """)

        return f"""\
<|system|>
{self._SYSTEM}
<|user|>
Analyse the following T20 cricket player and return a JSON object with these exact keys:
{{
  "attacking_impact_score": <0-100 float>,
  "defensive_contribution_score": <0-100 float>,
  "consistency_score": <0-100 float>,
  "pressure_performance_score": <0-100 float>,
  "injury_risk_longevity_score": <0-100 float, higher = more risky>,
  "overall_composite_score": <0-100 float>,
  "peak_phase": <"powerplay"|"middle-overs"|"death-overs"|"all-phases">,
  "batting_impact_tier": <"Elite"|"High"|"Medium"|"Low">,
  "bowling_impact_tier": <"Elite"|"High"|"Medium"|"Low"|"N/A">,
  "value_tier": <"Premium"|"Good Value"|"Bargain"|"Overpriced">,
  "one_line_verdict": <string max 20 words>
}}

Player Stats:
{stats_block}
<|assistant|>"""

    def _rule_based_analysis(self, p: Dict[str, Any]) -> Dict[str, Any]:
        """Deterministic fallback when Granite output is not parseable."""
        sr  = p.get("strike_rate") or 130
        avg = p.get("batting_avg") or 20
        eco = p.get("economy_rate") or 8.5
        wkt = p.get("wickets") or 0
        inj = p.get("injury_risk_score") or 30
        con = p.get("consistency_rating") or 70
        roi = p.get("roi_index") or 5

        attacking = min(100, max(0, (sr - 110) * 0.9 + (avg - 15) * 0.5))
        defensive = min(100, max(0, (10 - eco) * 8 + wkt * 0.3)) if eco else 10
        consistency = con
        pressure    = p.get("pressure_index") or 70
        inj_longevity = min(100, inj)
        composite   = round((attacking * 0.3 + defensive * 0.2 + consistency * 0.25 + pressure * 0.25), 1)

        value_tier = (
            "Bargain" if roi > 10 else
            "Good Value" if roi > 5 else
            "Premium" if roi > 2 else
            "Overpriced"
        )
        return {
            "attacking_impact_score": round(attacking, 1),
            "defensive_contribution_score": round(defensive, 1),
            "consistency_score": round(consistency, 1),
            "pressure_performance_score": round(pressure, 1),
            "injury_risk_longevity_score": round(inj_longevity, 1),
            "overall_composite_score": composite,
            "peak_phase": "all-phases",
            "batting_impact_tier": "High" if attacking > 65 else "Medium",
            "bowling_impact_tier": "High" if defensive > 65 else ("N/A" if wkt == 0 else "Medium"),
            "value_tier": value_tier,
            "one_line_verdict": f"{p['name']} is a {p['role'].lower()} with {value_tier.lower()} market positioning.",
        }
