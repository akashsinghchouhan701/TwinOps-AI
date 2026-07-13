# TASKS.md — TwinOps AI

## Milestone 1 — Architecture, Folder Structure, Database
- [x] Monorepo folder structure (backend/frontend/infra)
- [x] Normalized Postgres schema (17 tables, 9 domains)
- [x] Indexes, constraints, FK relationships
- [x] Audit log table
- [x] docker-compose for local Postgres + ChromaDB
- [x] .env.example
- [x] Review pass — 6 issues found and fixed (see CHANGELOG.md)
- [x] Schema validated against a live Postgres instance

## Milestone 2 — Backend
- [x] FastAPI project structure (app/core, models, schemas, api/v1, services)
- [x] SQLAlchemy async models mirroring schema.sql exactly (verified vs live DB)
- [x] Pydantic schemas (create/update/read variants)
- [x] DB session management (async engine, dependency-injected session)
- [x] JWT authentication (register, login; refresh deferred — see CHANGELOG known gaps)
- [x] Role-based authorization (admin/executive/analyst/viewer)
- [x] CRUD APIs: users(auth), departments, employees, projects, suppliers,
      inventory, orders, budgets, revenue, cloud-usage, kpis, scenarios,
      simulations, knowledge-documents, reports
- [x] Structured logging (JSON, per-request)
- [x] Global exception handling (consistent error envelope)
- [x] Business service layer (CRUDService + scenario/simulation/auth services)
- [x] Swagger/OpenAPI (verified schema generates, 33 paths, 56 component schemas)
- [x] Self-review pass (security + QA edge cases, see CHANGELOG)
- [x] Verify backend boots and responds to a live request against local Postgres
- [x] Document run/verify commands (see backend/README.md)
- [x] STOP — waiting for confirmation before Milestone 3

## Milestone 3 — AI Layer
- [x] Shared AsyncGroq client (single instance, cached, used by all 7 agents)
- [x] Structured outputs (JSON-schema mode with JSON-object fallback) for all 7 agents
- [x] Retry with exponential backoff for transient Groq/network errors
- [x] Shared LangGraph state schema (`AgentState`)
- [x] Planner Agent
- [x] Data Intelligence Agent (grounded in real Postgres data)
- [x] Knowledge Agent (RAG-ready via ChromaDB, degrades gracefully with 0 documents)
- [x] Simulation Agent
- [x] Risk Assessment Agent
- [x] Optimization Agent
- [x] Executive Report Agent
- [x] LangGraph pipeline wired via an extensible agent registry
- [x] AgentRun persistence per step (not just at the end) — running -> completed/failed
- [x] Simulation status lifecycle wired end-to-end (queued -> running -> completed/failed)
- [x] `POST /simulations/{id}/run` endpoint, with re-run guard (409)
- [x] Self-review pass — found and fixed a pre-existing timezone bug across
      6 model files (see CHANGELOG), and a ChromaDB client/server version mismatch
- [x] Verified: app imports, LangGraph compiles, graph topology correct
- [x] Verified live: full pipeline runs against real Postgres, fails
      gracefully (200 + status='failed') without a Groq key, AgentRun rows
      persist correctly for both success and failure paths
- [x] Verified: RAG layer degrades gracefully with ChromaDB unreachable/empty
- [x] No hardcoded API keys — confirmed via repo-wide grep
- [x] Live LLM test with a real Groq key — key provided; blocked by sandbox
      network egress (only `api.groq.com`-less allowlist available here), not
      by the key itself. Error-handling path exercised live instead (see
      CHANGELOG) — must be re-run against real Groq output on your machine
      or a network-unrestricted environment before trusting agent output quality.
- [x] Review pass across the full backend + AI layer — 1 real bug found and
      fixed (see CHANGELOG): `CRUDService.update()`
- [x] Update PROJECT_STATE.md, TASKS.md, CHANGELOG.md

## Milestone 4 — Frontend
- [x] Project scaffold: Vite + React + TypeScript + Tailwind, matching the
      `frontend/src/{components,pages,hooks,lib,types}` layout from Milestone 1
- [x] Design tokens (`tailwind.config.js`): "control room" palette, Space
      Grotesk/IBM Plex type system — see CHANGELOG for rationale
- [x] API client (`lib/api.ts`) — JWT interceptor, consistent error-envelope parsing
- [x] TypeScript types mirroring backend Pydantic schemas exactly (`types/index.ts`)
- [x] Auth context (`hooks/useAuth.tsx`) — login/logout/session restore against `/auth/me`
- [x] App shell: Sidebar (9 nav items), TopBar, ProtectedRoute
- [x] Landing page — signature element: live SVG schematic of the actual
      7-agent LangGraph pipeline (mirrors `AGENT_REGISTRY` exactly)
- [x] Login page
- [x] Executive dashboard — live data from `/departments`, `/suppliers`,
      `/inventory`, `/orders`, `/budgets`, `/kpis`, `/simulations`; KPI chart
      (Recharts) + recent simulations list
- [x] `tsc -b` and `vite build` both verified clean; `oxlint` clean (0 errors)
- [x] Scenario simulator (create scenario, trigger `/simulations/{id}/run`, watch agent trace live)
- [x] Digital twin workspace (live operational snapshot mirroring
      `simulation_orchestrator.py`'s own aggregates)
- [x] Business insights (KPI/revenue/cloud-usage trend charts)
- [x] Knowledge base (register/list `knowledge-documents` metadata records)
- [x] Agent activity (browse any simulation's 7-agent trace after the fact)
- [x] History (combined scenario + simulation run log)
- [x] Reports (list + generate against `/reports`)
- [x] Settings (honest account/session view — no fake editable fields,
      since the backend doesn't expose a user-update endpoint yet)
- [x] `tsc -b`, `vite build`, and `oxlint` all verified clean after adding
      the 8 new pages (0 errors; 3 benign co-located-export warnings, same
      category as the ones already present from Milestone 4's foundation)
- [ ] shadcn/ui integration (currently hand-rolled primitives in `components/ui`
      following the same conventions — cheap to formalize later; not required
      for functional completeness)
- [x] Milestone 4 functionally complete — every sidebar route now renders a
      real page wired to the live backend instead of `ComingSoon`

- [ ] STOP — Milestone 4 complete, ready for your review before Milestone 5

## Milestone 5 — Testing & Deployment
- [x] Backend tests written: `backend/tests/` — pytest + httpx `ASGIClient`,
      real (disposable) Postgres via per-test SAVEPOINT isolation, no SQLite
      (models use Postgres-only `JSONB`/`UUID` types). Covers auth, RBAC,
      the generic CRUD factory (incl. a regression test for the Milestone 2
      null-PATCH bug), and the scenario/simulation lifecycle including the
      AI pipeline's graceful-failure path with no Groq key. See
      `backend/README.md`'s "Running tests" section for what is/isn't covered.
- [ ] Backend tests **executed and passing** — could not be run in this
      sandbox (no outbound network access to install `pytest`/`httpx`/etc.,
      and no local Postgres instance available here — confirmed via a
      failed `pip install` and no `psql`/`pg_ctl` on `PATH`). Test files were
      syntax-checked (`python3 -m py_compile`) but not executed. **Action
      needed on your side**: run `pytest` per `backend/README.md` on a
      machine with normal network access and Postgres, and report back any
      failures.
- [ ] Deployment to Railway (needs your login/credentials)
- [x] Final README — root `README.md` and `backend/README.md` updated to
      reflect actual current status (Milestones 1-4 complete, corrected the
      stale Milestone-1-only status line and repo layout, documented the new
      test suite)
- [ ] STOP — Milestone 5 blocked on: (a) you running the new test suite
      somewhere with network + Postgres access and confirming it's green,
      and (b) Railway credentials for the deploy step.
