# ScoutIQ — The Player Recruitment Intelligence Agent 🏏

> **AI-powered T20/IPL scouting platform built on the IBM watsonx ecosystem**
> IBM Granite · pgvector Hybrid RAG · FastAPI · Next.js · IBM Cloud Code Engine

---

## IBM Cloud Architecture

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                        ScoutIQ — IBM Cloud Architecture                      │
│                                                                              │
│  ┌─────────────────┐    NL Query     ┌──────────────────────────────────┐    │
│  │  Next.js         │ ──────────────► │   FastAPI (IBM Code Engine)      │    │
│  │  Frontend        │ ◄────────────── │   4-Agent Orchestration Layer    │    │
│  │  (Vercel/CE)     │   JSON Results  └──────────┬───────────────────────┘    │
│  └─────────────────┘                             │                            │
│                                                  │                            │
│         ┌────────────────────────────────────────▼─────────────────────┐     │
│         │                  IBM watsonx.ai                               │     │
│         │   ┌─────────────────────────────────────────────────────┐    │     │
│         │   │  IBM Granite 3-8B Instruct (NL→SQL, Dossiers, H2H)  │    │     │
│         │   │  IBM Granite 34B Code (Complex reasoning)           │    │     │
│         │   │  IBM Slate 125M (768-dim dense embeddings)          │    │     │
│         │   └─────────────────────────────────────────────────────┘    │     │
│         └──────────────────────┬────────────────────────────────────────┘    │
│                                │                                             │
│         ┌──────────────────────▼──────────────────────┐                     │
│         │  IBM Cloud Databases for PostgreSQL          │                     │
│         │  (pgvector extension enabled)                │                     │
│         │  ┌──────────────────┐  ┌──────────────────┐ │                     │
│         │  │  players table   │  │ scouting_docs +  │ │                     │
│         │  │  (structured     │  │ VECTOR(768) col  │ │                     │
│         │  │   stats/metrics) │  │  IVFFlat index   │ │                     │
│         │  └──────────────────┘  └──────────────────┘ │                     │
│         └─────────────────────────────────────────────┘                     │
│                                │                                             │
│         ┌──────────────────────▼──────────────────────┐                     │
│         │  IBM Cloud Object Storage (COS)              │                     │
│         │  Bucket: scoutiq-documents                   │                     │
│         │  • scouting-reports/*.txt                   │                     │
│         │  • injury-logs/*.pdf                         │                     │
│         │  • match-telemetry/*.json                    │                     │
│         └─────────────────────────────────────────────┘                     │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 4-Agent Workflow

```
User Query
    │
    ▼
┌───────────────────────────────────┐
│  Agent 1: Player Data Agent       │  Hybrid RAG
│  SQL structured search            │  pgvector semantic search
│  IBM Granite NL→SQL translation   │  IBM Slate embeddings
└──────────────┬────────────────────┘
               │  player + doc context
               ▼
┌───────────────────────────────────┐
│  Agent 2: Performance Analysis    │  IBM Granite Reasoning
│  Composite scoring engine         │  Attacking / Defensive /
│  Injury Risk & Longevity calc     │  Consistency / Pressure
└──────────────┬────────────────────┘
               │  analysis JSON
               ▼
┌───────────────────────────────────┐
│  Agent 3: Recommendation Agent    │  Moneyball ROI optimizer
│  Squad gap detector               │  Greedy knapsack budget
│  Lookalike cosine search          │  Role quota enforcement
└──────────────┬────────────────────┘
               │  ranked candidates
               ▼
┌───────────────────────────────────┐
│  Agent 4: Scouting Insight Agent  │  IBM Granite Generation
│  Executive dossier (Pros/Cons)    │  Grounded prompts
│  H2H verdict & gap briefing       │  Max 350 words, cited stats
└───────────────────────────────────┘
```

---

## Project Structure

```
scoutiq/
├── backend/
│   ├── main.py                      # FastAPI app — all API routes
│   ├── requirements.txt
│   ├── embed_documents.py           # IBM Slate embedding ingestion job
│   └── agents/
│       ├── __init__.py
│       ├── watsonx_client.py        # IBM watsonx.ai Granite client
│       ├── player_data_agent.py     # Agent 1 — Hybrid RAG
│       ├── performance_agent.py     # Agent 2 — Granite Reasoning
│       ├── recommendation_agent.py  # Agent 3 — Moneyball optimizer
│       └── scouting_insight_agent.py# Agent 4 — Granite Generation
├── frontend/
│   ├── package.json
│   ├── tailwind.config.js
│   └── src/
│       ├── app/
│       │   ├── layout.tsx           # IBM Carbon navbar
│       │   ├── page.tsx             # Dashboard + NL Search
│       │   ├── players/page.tsx     # Paginated player browser
│       │   ├── compare/page.tsx     # H2H Radar + AI verdict
│       │   ├── lookalike/page.tsx   # Embedding-based finder
│       │   ├── budget/page.tsx      # Moneyball auction sim
│       │   └── gap/page.tsx         # Squad gap analysis
│       ├── components/
│       │   ├── KPICard.tsx
│       │   ├── PlayerCard.tsx
│       │   └── PlayerDossierModal.tsx
│       └── lib/
│           └── api.ts               # Typed API client
├── scripts/
│   └── generate_dataset.py          # Synthetic data generator (55 players)
├── infra/
│   └── code-engine-deploy.sh        # IBM Code Engine deploy commands
├── Dockerfile                       # Multi-stage image for Code Engine
├── .env.example                     # All required environment variables
└── README.md
```

---

## Quick Start

### 1. Prerequisites

- IBM Cloud account with watsonx.ai project
- IBM Cloud Databases for PostgreSQL instance (pgvector enabled)
- IBM Cloud Object Storage bucket
- Python 3.11+ · Node.js 20+

### 2. Configure Environment

```bash
cp .env.example .env
# Fill in WATSONX_APIKEY, WATSONX_PROJECT_ID, IBM_CLOUD_DB_URL, COS credentials
```

### 3. Backend Setup

```bash
cd backend
pip install -r requirements.txt

# Seed the database with 55 synthetic T20 players
cd ../scripts
python generate_dataset.py

# Generate pgvector embeddings via IBM Slate
cd ../backend
python embed_documents.py

# Start the API
uvicorn main:app --reload --port 8000
```

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

### 5. Deploy to IBM Cloud Code Engine

```bash
# See infra/code-engine-deploy.sh for full steps
ibmcloud login --apikey $WATSONX_APIKEY -r us-south
ibmcloud cr namespace-add scoutiq-ns
docker build -t us.icr.io/scoutiq-ns/scoutiq-api:latest .
docker push us.icr.io/scoutiq-ns/scoutiq-api:latest

ibmcloud ce secret create --name scoutiq-secrets --from-env-file .env
ibmcloud ce app create \
  --name scoutiq-api \
  --image us.icr.io/scoutiq-ns/scoutiq-api:latest \
  --env-from-secret scoutiq-secrets \
  --min-scale 1 --max-scale 5 \
  --cpu 0.5 --memory 2G --port 8080
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/players` | Filtered + sorted player list |
| GET | `/players/{id}` | Full player profile + documents |
| GET | `/players/{id}/analysis` | IBM Granite composite analysis |
| GET | `/players/{id}/dossier` | Granite-generated scouting dossier |
| POST | `/search/nl` | Natural language hybrid search |
| POST | `/lookalike` | Top-K embedding lookalikes |
| POST | `/compare` | H2H comparison + AI verdict |
| POST | `/simulate/budget` | Moneyball auction optimizer |
| POST | `/gap-analysis` | Squad gap detection + fills |
| GET | `/dashboard/kpi` | Executive KPI summary |

---

## IBM Foundation Models Used

| Model | Use Case |
|-------|----------|
| `ibm/granite-3-8b-instruct` | NL→SQL translation, dossier generation, H2H verdicts, gap briefings |
| `ibm/granite-34b-code-instruct` | Complex multi-step performance reasoning |
| `ibm/slate-125m-english-rtrvr` | 768-dim dense embeddings for pgvector semantic search |

---

## Database Schema (key tables)

### `players`
Stores all 50+ T20 player profiles with structured batting/bowling stats, composite AI scores, injury data, and Moneyball ROI index.

### `scouting_documents`
Stores unstructured scouting reports with a `VECTOR(768)` embedding column indexed using `IVFFlat` for fast approximate nearest-neighbour retrieval.

### `team_rosters`
Tracks squad compositions per team and season for gap analysis.

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `WATSONX_APIKEY` | IBM Cloud API key (watsonx.ai access) |
| `WATSONX_PROJECT_ID` | watsonx.ai project ID |
| `WATSONX_URL` | Regional endpoint (default: `us-south`) |
| `IBM_CLOUD_DB_URL` | PostgreSQL connection string (IBM Cloud Databases) |
| `IBM_COS_ENDPOINT` | IBM COS S3-compatible endpoint |
| `IBM_COS_BUCKET` | COS bucket name for scouting documents |
| `IBM_COS_ACCESS_KEY_ID` | HMAC access key |
| `IBM_COS_SECRET_ACCESS_KEY` | HMAC secret |
| `NEXT_PUBLIC_API_URL` | Frontend → backend base URL |

---

## License

Apache 2.0 — built with IBM watsonx, IBM Granite, IBM Cloud.
