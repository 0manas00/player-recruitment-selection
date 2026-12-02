"""
Agent 1 — Player Data Agent
Responsibilities:
  • Structured SQL queries against IBM Cloud PostgreSQL
  • Natural-language → SQL translation via IBM Granite
  • pgvector semantic search over scouting documents
  • Lookalike finder via cosine embedding similarity
"""

from __future__ import annotations
import os, json, re
from typing import Optional, List, Dict, Any
import psycopg2, psycopg2.extras

from .watsonx_client import get_granite_model, get_embedding_model

DB_URL = os.environ["IBM_CLOUD_DB_URL"]


def _conn():
    return psycopg2.connect(DB_URL, cursor_factory=psycopg2.extras.RealDictCursor)


class PlayerDataAgent:
    """
    Hybrid RAG agent: SQL (structured) + pgvector (unstructured) retrieval.
    Uses IBM Granite for NL→SQL translation.
    """

    # ── Structured retrieval ─────────────────────────────────
    def list_players(
        self,
        role: Optional[str] = None,
        nationality: Optional[str] = None,
        min_fit_score: float = 0,
        max_market_value: float = 999,
        sort_by: str = "fit_score",
        limit: int = 50,
        offset: int = 0,
    ) -> Dict[str, Any]:
        safe_sorts = {
            "fit_score", "roi_index", "market_value_cr",
            "strike_rate", "economy_rate", "batting_avg",
            "consistency_rating", "injury_risk_score",
        }
        sort_col = sort_by if sort_by in safe_sorts else "fit_score"
        filters, params = ["fit_score >= %(min_fit)s", "market_value_cr <= %(max_val)s"], {
            "min_fit": min_fit_score, "max_val": max_market_value,
        }
        if role:
            filters.append("role = %(role)s")
            params["role"] = role
        if nationality:
            filters.append("nationality = %(nat)s")
            params["nat"] = nationality

        where = "WHERE " + " AND ".join(filters)
        with _conn() as conn:
            cur = conn.cursor()
            cur.execute(f"SELECT COUNT(*) AS total FROM players {where}", params)
            total = cur.fetchone()["total"]
            cur.execute(
                f"SELECT * FROM players {where} ORDER BY {sort_col} DESC "
                f"LIMIT %(limit)s OFFSET %(offset)s",
                {**params, "limit": limit, "offset": offset},
            )
            rows = cur.fetchall()
        return {"total": total, "players": [dict(r) for r in rows]}

    def get_player(self, player_id: int) -> Optional[Dict[str, Any]]:
        with _conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM players WHERE id = %s", (player_id,))
            player = cur.fetchone()
            if not player:
                return None
            cur.execute(
                "SELECT doc_type, content, source_key FROM scouting_documents WHERE player_id = %s ORDER BY created_at DESC",
                (player_id,),
            )
            docs = cur.fetchall()
        result = dict(player)
        result["documents"] = [dict(d) for d in docs]
        return result

    # ── NL → SQL + Vector Hybrid Search ─────────────────────
    async def nl_hybrid_search(self, query: str) -> List[Dict[str, Any]]:
        """
        Step 1: Use IBM Granite to translate NL query → SQL WHERE clause.
        Step 2: Execute SQL for structured filter.
        Step 3: Run pgvector cosine search over scouting_documents.
        Step 4: Merge + rank results by composite score.
        """
        sql_where = await self._nl_to_sql(query)
        # Semantic vector search
        embed_model = get_embedding_model()
        query_vec   = embed_model.embed_query(query)

        with _conn() as conn:
            cur = conn.cursor()
            # Structured hits
            try:
                sql_query = f"""
                    SELECT p.*, 1.0 AS vector_score
                    FROM players p
                    WHERE {sql_where}
                    ORDER BY fit_score DESC LIMIT 25
                """
                cur.execute(sql_query)
                sql_hits = {r["id"]: dict(r) for r in cur.fetchall()}
            except Exception:
                # Granite may produce imperfect SQL; fallback to full scan
                cur.execute("SELECT * FROM players ORDER BY fit_score DESC LIMIT 25")
                sql_hits = {r["id"]: dict(r) for r in cur.fetchall()}

            # Vector hits — cosine similarity search
            vec_str = "[" + ",".join(map(str, query_vec)) + "]"
            cur.execute(
                """
                SELECT sd.player_id,
                       1 - (sd.embedding <=> %s::vector) AS vector_score
                FROM scouting_documents sd
                WHERE sd.embedding IS NOT NULL
                ORDER BY sd.embedding <=> %s::vector
                LIMIT 25
                """,
                (vec_str, vec_str),
            )
            vec_hits = {r["player_id"]: r["vector_score"] for r in cur.fetchall()}

            # Fetch player rows for vector-only hits
            missing_ids = [pid for pid in vec_hits if pid not in sql_hits]
            if missing_ids:
                cur.execute(
                    "SELECT * FROM players WHERE id = ANY(%s)", (missing_ids,)
                )
                for r in cur.fetchall():
                    sql_hits[r["id"]] = dict(r)

        # Merge scores: hybrid_score = 0.6 * fit_norm + 0.4 * vector_sim
        results = []
        for pid, pdata in sql_hits.items():
            fit_norm   = (pdata.get("fit_score") or 0) / 100.0
            vec_score  = vec_hits.get(pid, 0.0)
            hybrid     = round(0.6 * fit_norm + 0.4 * vec_score, 4)
            pdata["hybrid_score"] = hybrid
            results.append(pdata)

        results.sort(key=lambda x: x["hybrid_score"], reverse=True)
        return results[:20]

    async def _nl_to_sql(self, query: str) -> str:
        """IBM Granite → SQL WHERE clause for players table."""
        model = get_granite_model(max_new_tokens=256, temperature=0.1)
        schema_hint = textwrap.dedent("""\
            Table: players
            Columns: id, name, age, nationality, role, batting_style, bowling_style,
                     current_ipl_team, market_value_cr, matches, innings, runs,
                     batting_avg, strike_rate, fifties, hundreds, fours, sixes,
                     dot_ball_pct, boundary_pct, powerplay_sr, death_sr,
                     vs_spin_sr, vs_pace_sr, wickets, bowling_avg, economy_rate,
                     bowling_sr, dot_ball_bowling_pct, death_economy, pp_economy,
                     pressure_index, consistency_rating, injury_risk_score,
                     injury_incidents_3yr, availability_pct, fit_score, roi_index
        """)
        prompt = f"""\
<|system|>
You are a PostgreSQL expert. Given a natural language query about cricket players,
output ONLY a valid SQL WHERE clause (no SELECT, no FROM). Use only the columns listed.
If a column is not applicable, skip it. Output nothing else — just the WHERE clause.
<|user|>
Schema:
{schema_hint}
Natural language query: "{query}"
SQL WHERE clause:
<|assistant|>"""
        response = model.generate_text(prompt=prompt)
        where = response.strip().lstrip("WHERE").strip()
        # Sanitise: reject anything with ; DROP etc.
        if re.search(r"(;|\bDROP\b|\bDELETE\b|\bTRUNCATE\b|\bINSERT\b|\bUPDATE\b)", where, re.I):
            return "TRUE"
        return where or "TRUE"

    # ── Lookalike Finder ─────────────────────────────────────
    async def find_lookalikes(self, player_name: str, top_k: int = 3) -> Dict[str, Any]:
        """Find top-K lookalikes using pgvector cosine similarity on scouting embeddings."""
        with _conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT id FROM players WHERE name ILIKE %s LIMIT 1",
                (f"%{player_name}%",),
            )
            row = cur.fetchone()
            if not row:
                return {"error": f"Player '{player_name}' not found"}
            player_id = row["id"]

            # Get this player's embedding
            cur.execute(
                "SELECT embedding FROM scouting_documents WHERE player_id = %s AND embedding IS NOT NULL LIMIT 1",
                (player_id,),
            )
            emb_row = cur.fetchone()
            if not emb_row:
                return {"error": "No embedding found for this player — run embed_documents.py first"}

            # Cosine similarity search excluding self
            cur.execute(
                """
                SELECT p.*, 1 - (sd.embedding <=> %s::vector) AS similarity
                FROM scouting_documents sd
                JOIN players p ON sd.player_id = p.id
                WHERE sd.player_id != %s AND sd.embedding IS NOT NULL
                ORDER BY sd.embedding <=> %s::vector
                LIMIT %s
                """,
                (emb_row["embedding"], player_id, emb_row["embedding"], top_k),
            )
            lookalikes = [dict(r) for r in cur.fetchall()]
            cur.execute("SELECT * FROM players WHERE id = %s", (player_id,))
            source = dict(cur.fetchone())

        return {"source_player": source, "lookalikes": lookalikes}


import textwrap
