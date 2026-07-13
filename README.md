# TwinOps AI — The Autonomous Digital Twin for Business Decision Intelligence

## Status

| Milestone | Scope | Status |
|---|---|---|
| 1 | Architecture, folder structure, database | ✅ Complete |
| 2 | Backend: FastAPI, models, schemas, auth, CRUD, Swagger | ✅ Complete |
| 3 | AI layer: LangGraph agents, RAG | ✅ Implemented & structurally verified — a real Groq completion still needs to be run from an unrestricted-network environment (see `PROJECT_STATE.md`) |
| 4 | Frontend: dashboard, simulation UI | ✅ Complete — all 9 sidebar routes are real pages wired to the live backend |
| 5 | Testing, deployment, README | 🔄 In progress — backend test suite added (see `backend/README.md`'s "Running tests"); Railway deployment is blocked pending your login/credentials |

See `PROJECT_STATE.md` for the full narrative history, `TASKS.md` for the
per-milestone checklist, and `CHANGELOG.md` for what changed and why in each
session.

### Stack
- Frontend: React 19 + TypeScript + Vite + TailwindCSS + Recharts (`framer-motion`
  installed, reserved for later page-transition polish; hand-rolled `components/ui`
  primitives follow shadcn/ui's conventions so adopting it later is additive)
- Backend: FastAPI (async SQLAlchemy 2.0, JWT auth, RBAC, Swagger)
- AI: LangGraph + LangChain, Groq (`llama-3.3-70b-versatile`), 7-agent pipeline
- DB: PostgreSQL (normalized schema, see `infra/schema.sql`)
- Vector store: ChromaDB + Sentence Transformers embeddings (RAG)
- Deployment target: Railway

### Repo layout
```
twinops-ai/
  backend/
    app/
      api/v1/       # versioned REST routers (auth, scenarios, simulations,
                     # generic CRUD routers built by api/v1/crud_factory.py)
      core/         # config, security/JWT, RBAC deps, error envelope
      models/       # SQLAlchemy 2.0 async models (17 tables, 9 domains)
      schemas/      # Pydantic request/response schemas
      ai/           # Milestone 3 AI layer:
        agents/     #   7 LangGraph agent nodes (planner -> ... -> executive_report)
        groq_client.py, state.py, schemas.py, graph.py, rag_service.py
      services/     # business logic: CRUDService, scenario/simulation
                     # services, simulation_orchestrator (runs the AI graph)
      db/           # async engine/session
    tests/          # Milestone 5 pytest suite (see backend/README.md)
    alembic/        # migration scaffolding (schema.sql remains source of truth for now)
    .env.example
  frontend/
    src/
      components/{ui,layout,dashboard,simulator,twin}
      pages/        # all 9 sidebar routes are real, live-data pages
      hooks/        # useAuth (session/JWT/ProtectedRoute)
      lib/          # api.ts — shared Axios instance, JWT interceptor, error unwrapper
      types/        # hand-checked against backend/app/schemas/*.py
  infra/
    schema.sql          # source-of-truth DDL
    docker-compose.yml   # local Postgres + ChromaDB for the demo
```
_Note: `backend/app/agents/` is an empty leftover from the Milestone 1 planning
layout — the real agent modules live in `backend/app/ai/agents/`, built that
way during Milestone 3. Left in place rather than deleted since it's inert,
but flagging it here so it isn't mistaken for missing code._

### Database design notes
9 core domains, fully normalized (3NF), FK constraints with explicit `ON DELETE` policy,
GIN index on scenario JSONB params for fast filtering, append-only `audit_logs` table
capturing actor/action/entity/metadata for every mutating operation. `agent_runs` table
gives the multi-agent system a queryable execution trace (per-agent input/output state,
confidence, latency) — this doubles as the data source for the "Agent Activity" and
"Agent Execution Timeline" dashboard panels.

### Run it locally
```bash
# 1. Database + vector store
cd infra
docker compose up -d
# Postgres on localhost:5432 (db: twinops, user: twinops)
# ChromaDB on localhost:8001

# 2. Backend — see backend/README.md for full detail (env vars, smoke tests, running the test suite)
cd ../backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your GROQ_API_KEY to actually run the AI pipeline
uvicorn app.main:app --reload --port 8000

# 3. Frontend — see frontend/README.md
cd ../frontend
npm install
cp .env.example .env
npm run dev
```

### What's left (Milestone 5)
- [x] Backend automated test suite (`backend/tests/`) — auth, RBAC, generic
      CRUD lifecycle + a regression test for the Milestone 2 null-PATCH bug,
      scenario/simulation lifecycle including the AI pipeline's
      graceful-failure path. Written and syntax-checked in this session, but
      **not yet executed here** — this sandbox has no outbound network
      access and no Postgres/Python-package availability, so the suite must
      be run from a normal machine or CI. See `backend/README.md`'s "Running
      tests" section for exact setup/run steps and what is/isn't covered.
- [ ] Deployment to Railway — blocked on your Railway login/credentials.
      Once you're ready, share access (or run `railway login` /
      `railway up` yourself following Railway's standard flow for a
      FastAPI + Postgres + static-frontend app) and this can proceed.
- [x] Root/backend README brought up to date with actual current state
      (this file + `backend/README.md`).
