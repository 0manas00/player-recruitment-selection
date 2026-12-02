"""
ScoutIQ — Synthetic Dataset Generator
Sport: Cricket (T20 / IPL)
Populates IBM Cloud PostgreSQL (pgvector) with 50+ realistic players,
their structured stats, and unstructured scouting report text blobs.

Usage:
    pip install psycopg2-binary faker numpy
    python generate_dataset.py
"""

import os
import json
import random
import textwrap
import datetime
import psycopg2
from faker import Faker
import numpy as np

fake = Faker("en_IN")
random.seed(42)
np.random.seed(42)

DB_URL = os.getenv("IBM_CLOUD_DB_URL", "postgresql://user:pass@localhost:5432/scoutiq")

# ─────────────────────────────────────────────────────────────
# 1. STATIC REFERENCE DATA
# ─────────────────────────────────────────────────────────────
NATIONALITIES = [
    "India", "Australia", "England", "South Africa", "New Zealand",
    "West Indies", "Pakistan", "Sri Lanka", "Bangladesh", "Afghanistan",
]

BATTING_STYLES = ["Right-hand bat", "Left-hand bat"]
BOWLING_STYLES = [
    "Right-arm fast", "Left-arm fast", "Right-arm medium-fast",
    "Right-arm off-break", "Left-arm orthodox", "Leg-break googly",
    "Right-arm medium", "Left-arm wrist-spin",
]

PLAYER_ROLES = ["Batter", "Bowler", "All-rounder", "Wicket-keeper Batter"]

IPL_TEAMS = [
    "Mumbai Indians", "Chennai Super Kings", "Royal Challengers Bengaluru",
    "Kolkata Knight Riders", "Delhi Capitals", "Rajasthan Royals",
    "Sunrisers Hyderabad", "Punjab Kings", "Gujarat Titans", "Lucknow Super Giants",
]

STRENGTHS_POOL = [
    "aggressive power-hitting", "excellent footwork against spin",
    "calm under pressure", "exceptional death-over hitting",
    "high dot-ball percentage as a bowler", "consistent powerplay performer",
    "strong running between wickets", "effective against left-arm pace",
    "quality reverse swing", "dangerous yorker specialist",
    "big match temperament", "excellent catching in the deep",
    "effective with the new ball", "reliable in pressure chases",
    "outstanding fielding reflexes",
]

WEAKNESSES_POOL = [
    "struggles against quality leg-spin", "susceptible to short-pitched delivery",
    "poor economy in death overs", "below-average fielding",
    "low strike rate in powerplay as batter", "inconsistent in away conditions",
    "vulnerable against left-arm pace around the wicket",
    "tendency to play rash shots when set", "high no-ball frequency",
    "poor form in day games", "erratic line and length outside off stump",
]

COACH_NOTES_TEMPLATES = [
    "{name} has shown tremendous improvement in his {aspect}. His {metric} in the last season "
    "was among the top 5 in the league. However, selectors should monitor his {weakness} "
    "before finalising the auction bid. Recommend signing for {budget} range.",

    "Observed {name} during the {tournament} series. His ability to {strength} sets him apart "
    "from similar profiles. The coaching staff at {prev_team} confirmed he has excellent "
    "off-field discipline. Medical clearance obtained post {injury}.",

    "{name} is a textbook {role} who offers tactical versatility. His {metric} suggests "
    "he peaks in evening conditions. Comparable to {comparable} in terms of "
    "power index and consistency. Prioritise in the ₹{budget} crore slab at auction.",

    "Scouting report #{scout_id}: {name} was evaluated across {matches} T20 matches. "
    "Key observation — {strength}. The {weakness} remains a concern but coaching "
    "intervention can resolve it within one IPL cycle. Overall recommendation: HIGH priority.",
]

TOURNAMENTS = [
    "IPL 2024", "SA20 2024", "BBL 2023-24", "PSL 2024",
    "T20 World Cup 2024", "Vitality Blast 2024", "ILT20 2024",
]

COMPARABLES = [
    "Suryakumar Yadav", "Jos Buttler", "Rashid Khan", "Jasprit Bumrah",
    "David Warner", "Virat Kohli", "AB de Villiers", "MS Dhoni",
    "Glenn Maxwell", "Hardik Pandya",
]

INJURIES = [
    "hamstring strain", "shoulder surgery", "ankle ligament tear",
    "lower back spasm", "thumb fracture", "quad injury", "rib stress fracture",
]

# ─────────────────────────────────────────────────────────────
# 2. STAT GENERATORS PER ROLE
# ─────────────────────────────────────────────────────────────

def batter_stats():
    matches = random.randint(30, 180)
    innings = int(matches * random.uniform(0.85, 0.98))
    runs = random.randint(600, 4800)
    avg = round(runs / max(innings - random.randint(0, 8), 1), 2)
    sr = round(random.uniform(118, 185), 2)
    fifties = random.randint(2, 28)
    hundreds = random.randint(0, 6)
    fours = random.randint(60, 400)
    sixes = random.randint(20, 220)
    dot_pct = round(random.uniform(28, 55), 2)
    boundary_pct = round(random.uniform(35, 62), 2)
    pp_sr = round(random.uniform(100, 165), 2)       # powerplay strike rate
    death_sr = round(random.uniform(130, 210), 2)    # death overs SR
    spin_sr = round(random.uniform(100, 175), 2)     # vs spin
    pace_sr = round(random.uniform(110, 180), 2)     # vs pace
    pressure_index = round(random.uniform(60, 98), 2)
    consistency = round(random.uniform(55, 92), 2)
    return {
        "matches": matches, "innings": innings, "runs": runs,
        "batting_avg": avg, "strike_rate": sr, "fifties": fifties,
        "hundreds": hundreds, "fours": fours, "sixes": sixes,
        "dot_ball_pct": dot_pct, "boundary_pct": boundary_pct,
        "powerplay_sr": pp_sr, "death_sr": death_sr,
        "vs_spin_sr": spin_sr, "vs_pace_sr": pace_sr,
        "pressure_index": pressure_index, "consistency_rating": consistency,
        # bowling mostly nil for pure batter
        "wickets": 0, "bowling_avg": None, "economy_rate": None,
        "bowling_sr": None, "dot_ball_bowling_pct": None,
        "death_economy": None, "pp_economy": None,
    }

def bowler_stats():
    matches = random.randint(30, 160)
    overs = round(matches * random.uniform(3.5, 4.0), 1)
    wickets = random.randint(30, 160)
    bowl_avg = round(random.uniform(18, 38), 2)
    economy = round(random.uniform(6.8, 9.8), 2)
    bowl_sr = round(random.uniform(12, 24), 2)
    dot_bowl = round(random.uniform(32, 55), 2)
    death_eco = round(random.uniform(8.5, 12.5), 2)
    pp_eco = round(random.uniform(6.0, 8.5), 2)
    pressure_index = round(random.uniform(60, 97), 2)
    consistency = round(random.uniform(55, 90), 2)
    return {
        "matches": matches, "innings": matches,
        "runs": 0, "batting_avg": None, "strike_rate": None,
        "fifties": 0, "hundreds": 0, "fours": 0, "sixes": 0,
        "dot_ball_pct": None, "boundary_pct": None,
        "powerplay_sr": None, "death_sr": None,
        "vs_spin_sr": None, "vs_pace_sr": None,
        "pressure_index": pressure_index, "consistency_rating": consistency,
        "wickets": wickets, "bowling_avg": bowl_avg,
        "economy_rate": economy, "bowling_sr": bowl_sr,
        "dot_ball_bowling_pct": dot_bowl, "death_economy": death_eco,
        "pp_economy": pp_eco,
    }

def allrounder_stats():
    b = batter_stats()
    bw = bowler_stats()
    b["wickets"] = bw["wickets"]
    b["bowling_avg"] = bw["bowling_avg"]
    b["economy_rate"] = bw["economy_rate"]
    b["bowling_sr"] = bw["bowling_sr"]
    b["dot_ball_bowling_pct"] = bw["dot_ball_bowling_pct"]
    b["death_economy"] = bw["death_economy"]
    b["pp_economy"] = bw["pp_economy"]
    return b

def wk_batter_stats():
    s = batter_stats()
    s["dismissals"] = random.randint(40, 220)
    s["stumpings"] = random.randint(10, 80)
    return s

ROLE_STAT_FN = {
    "Batter": batter_stats,
    "Bowler": bowler_stats,
    "All-rounder": allrounder_stats,
    "Wicket-keeper Batter": wk_batter_stats,
}

# ─────────────────────────────────────────────────────────────
# 3. SCOUTING REPORT GENERATOR
# ─────────────────────────────────────────────────────────────

def generate_scouting_report(player: dict) -> str:
    template = random.choice(COACH_NOTES_TEMPLATES)
    strengths = random.sample(STRENGTHS_POOL, k=3)
    weaknesses = random.sample(WEAKNESSES_POOL, k=2)
    report = template.format(
        name=player["name"],
        aspect=random.choice(["batting consistency", "bowling variations", "fielding reflexes"]),
        metric=random.choice(["strike rate", "economy rate", "batting average", "consistency index"]),
        weakness=weaknesses[0],
        budget=random.randint(1, 18),
        tournament=random.choice(TOURNAMENTS),
        strength=strengths[0],
        prev_team=random.choice(IPL_TEAMS),
        injury=random.choice(INJURIES),
        role=player["role"].lower(),
        comparable=random.choice(COMPARABLES),
        scout_id=random.randint(1000, 9999),
        matches=random.randint(10, 30),
    )
    pros_cons = f"""

--- DETAILED ANALYSIS ---
Strengths:
{chr(10).join(f'  • {s}' for s in strengths)}

Weaknesses:
{chr(10).join(f'  • {w}' for w in weaknesses)}

Tactical Fit: {player['name']} is best suited for the {random.choice(['top-order', 'middle-order', 'lower-order', 'powerplay bowling', 'death bowling', 'spin bowling'])} role.
Season of peak performance: {random.choice(['2022', '2023', '2024', '2022-23', '2023-24'])}.
Physical Profile: Height {random.randint(165, 192)}cm | Weight {random.randint(68, 92)}kg.
Injury History: {random.choice(INJURIES)} ({random.randint(1, 4)} incidents in last 3 years).
Availability: {random.randint(70, 100)}% match availability in last 24 months.
Market Value Estimate: ₹{random.randint(1, 20)} crore.
Recommendation: {'HIGH' if random.random() > 0.4 else 'MEDIUM'} priority.
"""
    return report + pros_cons

# ─────────────────────────────────────────────────────────────
# 4. PLAYER GENERATOR
# ─────────────────────────────────────────────────────────────

def generate_players(n: int = 55):
    players = []
    for i in range(n):
        role = random.choice(PLAYER_ROLES)
        nationality = random.choice(NATIONALITIES)
        name = fake.name_male() if random.random() > 0.05 else fake.name_female()
        age = random.randint(18, 36)
        market_value_cr = round(random.uniform(0.5, 20.0), 2)
        ipl_team = random.choice(IPL_TEAMS + [None, None])  # some unsigned
        batting_style = random.choice(BATTING_STYLES)
        bowling_style = random.choice(BOWLING_STYLES) if role != "Batter" else random.choice(BOWLING_STYLES[:3])

        stats = ROLE_STAT_FN[role]()
        matches = stats["matches"]
        injury_incidents = random.randint(0, 5)
        availability_pct = round(random.uniform(60, 100), 1)
        # Injury risk: higher incidents + lower availability = higher risk (0-100)
        injury_risk_score = round(
            min(100, (injury_incidents * 12) + ((100 - availability_pct) * 0.8)), 1
        )
        # Composite fit score
        base = 50
        if stats.get("strike_rate"):
            base += (stats["strike_rate"] - 130) * 0.15
        if stats.get("economy_rate"):
            base += (9 - stats["economy_rate"]) * 2.5
        if stats.get("consistency_rating"):
            base += (stats["consistency_rating"] - 70) * 0.3
        fit_score = round(min(99, max(40, base + random.uniform(-8, 8))), 1)
        roi_index = round(fit_score / max(market_value_cr, 0.5), 2)  # Moneyball ROI

        player = {
            "id": i + 1,
            "name": name,
            "age": age,
            "nationality": nationality,
            "role": role,
            "batting_style": batting_style,
            "bowling_style": bowling_style,
            "current_ipl_team": ipl_team,
            "market_value_cr": market_value_cr,
            "injury_risk_score": injury_risk_score,
            "injury_incidents_3yr": injury_incidents,
            "availability_pct": availability_pct,
            "fit_score": fit_score,
            "roi_index": roi_index,
            **stats,
        }
        player["scouting_report"] = generate_scouting_report(player)
        players.append(player)
    return players

# ─────────────────────────────────────────────────────────────
# 5. DATABASE SCHEMA + SEED
# ─────────────────────────────────────────────────────────────

SCHEMA_SQL = """
-- Enable pgvector
CREATE EXTENSION IF NOT EXISTS vector;

-- ── Players master table ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS players (
    id                      SERIAL PRIMARY KEY,
    name                    VARCHAR(120) NOT NULL,
    age                     SMALLINT,
    nationality             VARCHAR(60),
    role                    VARCHAR(40),
    batting_style           VARCHAR(40),
    bowling_style           VARCHAR(60),
    current_ipl_team        VARCHAR(80),
    market_value_cr         NUMERIC(5,2),   -- ₹ crore

    -- Batting stats
    matches                 INT,
    innings                 INT,
    runs                    INT,
    batting_avg             NUMERIC(6,2),
    strike_rate             NUMERIC(6,2),
    fifties                 INT,
    hundreds                INT,
    fours                   INT,
    sixes                   INT,
    dot_ball_pct            NUMERIC(5,2),
    boundary_pct            NUMERIC(5,2),
    powerplay_sr            NUMERIC(6,2),
    death_sr                NUMERIC(6,2),
    vs_spin_sr              NUMERIC(6,2),
    vs_pace_sr              NUMERIC(6,2),

    -- Bowling stats
    wickets                 INT,
    bowling_avg             NUMERIC(6,2),
    economy_rate            NUMERIC(5,2),
    bowling_sr              NUMERIC(6,2),
    dot_ball_bowling_pct    NUMERIC(5,2),
    death_economy           NUMERIC(5,2),
    pp_economy              NUMERIC(5,2),

    -- Composite scores
    pressure_index          NUMERIC(5,2),
    consistency_rating      NUMERIC(5,2),
    injury_risk_score       NUMERIC(5,2),
    injury_incidents_3yr    SMALLINT,
    availability_pct        NUMERIC(5,2),
    fit_score               NUMERIC(5,2),   -- 0-100
    roi_index               NUMERIC(8,2),   -- fit_score / market_value

    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW()
);

-- ── Scouting documents table with pgvector embedding ─────────
CREATE TABLE IF NOT EXISTS scouting_documents (
    id              SERIAL PRIMARY KEY,
    player_id       INT REFERENCES players(id) ON DELETE CASCADE,
    doc_type        VARCHAR(40) DEFAULT 'scouting_report',  -- scouting_report | injury_log | match_telemetry
    content         TEXT NOT NULL,
    source_key      VARCHAR(255),  -- IBM COS object key
    embedding       VECTOR(768),   -- IBM Granite/Slate 768-dim embedding
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Team roster table ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS team_rosters (
    id              SERIAL PRIMARY KEY,
    team_name       VARCHAR(80) NOT NULL,
    player_id       INT REFERENCES players(id) ON DELETE CASCADE,
    season          VARCHAR(10) DEFAULT '2025',
    slot_type       VARCHAR(40),  -- overseas | local | marquee
    salary_cr       NUMERIC(5,2),
    added_at        TIMESTAMPTZ DEFAULT NOW()
);

-- ── Indexes ──────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_players_role           ON players(role);
CREATE INDEX IF NOT EXISTS idx_players_nationality    ON players(nationality);
CREATE INDEX IF NOT EXISTS idx_players_fit_score      ON players(fit_score DESC);
CREATE INDEX IF NOT EXISTS idx_players_roi            ON players(roi_index DESC);
CREATE INDEX IF NOT EXISTS idx_scouting_player        ON scouting_documents(player_id);
-- IVFFlat index for fast approximate nearest-neighbour search
CREATE INDEX IF NOT EXISTS idx_embedding_ivfflat
    ON scouting_documents USING ivfflat (embedding vector_cosine_ops) WITH (lists = 50);
"""

INSERT_PLAYER_SQL = """
INSERT INTO players (
    name, age, nationality, role, batting_style, bowling_style,
    current_ipl_team, market_value_cr,
    matches, innings, runs, batting_avg, strike_rate, fifties, hundreds,
    fours, sixes, dot_ball_pct, boundary_pct, powerplay_sr, death_sr,
    vs_spin_sr, vs_pace_sr, wickets, bowling_avg, economy_rate,
    bowling_sr, dot_ball_bowling_pct, death_economy, pp_economy,
    pressure_index, consistency_rating,
    injury_risk_score, injury_incidents_3yr, availability_pct,
    fit_score, roi_index
) VALUES (
    %(name)s, %(age)s, %(nationality)s, %(role)s, %(batting_style)s, %(bowling_style)s,
    %(current_ipl_team)s, %(market_value_cr)s,
    %(matches)s, %(innings)s, %(runs)s, %(batting_avg)s, %(strike_rate)s,
    %(fifties)s, %(hundreds)s, %(fours)s, %(sixes)s, %(dot_ball_pct)s,
    %(boundary_pct)s, %(powerplay_sr)s, %(death_sr)s, %(vs_spin_sr)s, %(vs_pace_sr)s,
    %(wickets)s, %(bowling_avg)s, %(economy_rate)s, %(bowling_sr)s,
    %(dot_ball_bowling_pct)s, %(death_economy)s, %(pp_economy)s,
    %(pressure_index)s, %(consistency_rating)s,
    %(injury_risk_score)s, %(injury_incidents_3yr)s, %(availability_pct)s,
    %(fit_score)s, %(roi_index)s
) RETURNING id;
"""

INSERT_DOC_SQL = """
INSERT INTO scouting_documents (player_id, doc_type, content, source_key)
VALUES (%(player_id)s, %(doc_type)s, %(content)s, %(source_key)s)
RETURNING id;
"""

# ─────────────────────────────────────────────────────────────
# 6. MAIN
# ─────────────────────────────────────────────────────────────

def main():
    print("ScoutIQ -- Synthetic Dataset Generator")
    print("=" * 50)

    players = generate_players(55)
    print(f"[OK] Generated {len(players)} synthetic player profiles")

    # Dump to JSON for inspection / COS upload
    json_path = os.path.join(os.path.dirname(__file__), "players_seed.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(players, f, indent=2, default=str)
    print(f"[OK] Saved to {json_path}")

    # Connect to IBM Cloud PostgreSQL
    print("\nConnecting to IBM Cloud PostgreSQL...")
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()

        # Apply schema
        print("Applying schema...")
        cur.execute(SCHEMA_SQL)
        conn.commit()
        print("[OK] Schema applied")

        # Seed players
        print("Seeding players...")
        for p in players:
            cur.execute(INSERT_PLAYER_SQL, p)
            db_id = cur.fetchone()[0]

            # Scouting document (embedding populated later by embedding service)
            cos_key = f"scouting-reports/{db_id:04d}_{p['name'].replace(' ', '_')}.txt"
            cur.execute(INSERT_DOC_SQL, {
                "player_id": db_id,
                "doc_type": "scouting_report",
                "content": p["scouting_report"],
                "source_key": cos_key,
            })

        conn.commit()
        print(f"[OK] Inserted {len(players)} players + scouting documents")
        cur.close()
        conn.close()

    except psycopg2.OperationalError as e:
        print(f"\n[WARN] DB connection failed (expected in dev without IBM Cloud creds):\n   {e}")
        print("   The JSON seed file is still usable for local development.")

    print("\n[DONE] Next steps:")
    print("   1. Set IBM_CLOUD_DB_URL env var and re-run to populate IBM Cloud PostgreSQL")
    print("   2. Run backend/embed_documents.py to generate & store pgvector embeddings")
    print("   3. Upload scouting reports to IBM Cloud Object Storage")

if __name__ == "__main__":
    main()
