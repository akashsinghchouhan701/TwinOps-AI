# PROJECT_STATE.md — TwinOps AI

_Last updated: Milestone 5 started — backend automated test suite written
(not yet executable in this sandbox — see below); root/backend READMEs
brought up to date._

## Milestone status

| Milestone | Scope | Status |
|---|---|---|
| 1 | Architecture, folder structure, database | ✅ Complete (reviewed & fixed) |
| 2 | Backend: FastAPI, models, schemas, auth, CRUD, Swagger | ✅ Complete (self-reviewed, live-tested); 1 bug found & fixed in this session's review (see CHANGELOG) |
| 3 | AI layer: LangGraph agents, RAG | 🔄 Implemented & structurally verified — real Groq key provided, but the live LLM call itself is blocked by this sandbox's network egress allowlist (not a code or key problem — see CHANGELOG). Must be run from an unrestricted environment. |
| 4 | Frontend: dashboard, simulation UI | ✅ Complete — all 9 sidebar routes are real pages wired to the live backend (see this session's additions below); shadcn/ui formalization deferred (cosmetic, not functional) |
| 5 | Testing, deployment, README | 🔄 In progress — backend `pytest` suite written this session; READMEs updated. Blocked on: (a) you running the suite where Postgres + network are available, (b) Railway credentials for deploy. |

## Milestone 5 — this session

### Backend test suite (`backend/tests/`)
Added a `pytest` + `httpx.AsyncClient` suite (39 tests across 5 files, plus
`conftest.py` for fixtures) that
exercises the FastAPI app in-process (`ASGITransport`, no running server
needed) against a real, disposable Postgres database — deliberately **not**
SQLite, because several models use Postgres-only `JSONB`/`UUID` dialect
types that don't compile against SQLite's DDL compiler, and because FK
cascade/RESTRICT behavior and CHECK constraints are themselves part of what's
being tested. Each test runs inside its own outer transaction with a
SQLAlchemy 2.0 `join_transaction_mode="create_savepoint"` session, so the
app's own internal `session.commit()` calls only release a savepoint —
tests never leak data into each other regardless of order, and there's no
need to drop/recreate tables between tests (only once per session).

Coverage: auth (register/login/`/auth/me`, duplicate email, weak password,
invalid role, malformed token), the generic CRUD factory via
departments/employees as representative resources (create/list/get/patch/
delete, 404, duplicate-constraint 409, FK-restrict 409, pagination), RBAC
(viewer read-only, analyst write-but-not-delete, unauthenticated 401),
scenario/simulation lifecycle (invalid `scenario_type` 409, the `/run`
endpoint's graceful-failure path with no Groq key, the re-run guard, and
`AgentRun` persistence surviving a failed run), and field-level validation
on a couple of resources as a representative sample. Full list in
`backend/README.md`'s "Running tests" section.

**Includes a regression test** for the Milestone 2 review-pass bug
(`CRUDService.update()` silently dropping explicit `null` PATCH values) —
so if that ever reappears, the suite catches it instead of relying on
memory of a past review.

### Known limitation — could not execute the suite in this sandbox
This sandbox has no outbound network access (`pip install` fails with "no
matching distribution found" — confirmed, not assumed) and no local Postgres
instance (no `psql`/`pg_ctl` on `PATH`, confirmed via `which`). So the test
files were written carefully against the actual route/service/model code
(reading every relevant file first, not written from memory) and verified
with `python3 -m py_compile` for syntax only — **they have not actually been
run, and "written" is not the same claim as "passing."** Per
`backend/README.md`, running them requires: a machine or CI with normal
network access, a Postgres instance (the existing `infra/docker-compose.yml`
works), `pip install -r requirements.txt -r requirements-dev.txt`, then
`pytest`. Please run this and report back anything that fails — the tests
were designed to be correct against the code as read, but "verified live"
(this project's own stated bar throughout Milestones 1-3) is not a claim
being made here yet.

### READMEs
- Root `README.md`: replaced the stale "Milestone 1 complete" status line
  and Milestone-1-only repo layout with an accurate Milestone 1-5 status
  table and the real current layout (including `app/ai/agents/` where the
  agents actually live, and noting `app/agents/` is an inert leftover from
  the original Milestone 1 planning layout, not deleted but flagged so it
  isn't mistaken for missing code).
- `backend/README.md`: added a "Running tests" section with exact setup/run
  commands and a coverage summary.

## Review pass — this session (Milestones 1-3)
Went through every backend/AI-layer file line by line rather than trusting the
prior "complete" status at face value. Found and fixed one real bug:
`CRUDService.update()` silently discarded any field a client explicitly set to
`null` in a PATCH request (e.g. clearing `EmployeeUpdate.department_id`),
because it redundantly re-filtered `is not None` on a dict that
`build_crud_router` had already pre-filtered with `exclude_unset=True` — the
two filters fought each other and the wrong one won. Fixed and verified live
against an in-memory SQLite round-trip (explicit null now clears the field;
a separate partial update still leaves other fields untouched). Full details
in CHANGELOG.md.

Also re-verified (not just re-read) the structural claims from Milestone 3:
fresh dependency install, `app.main` imports cleanly, the LangGraph pipeline
compiles with the exact documented topology, and RAG degrades to `[]` against
an unreachable ChromaDB host. The one thing that could **not** be verified
here is a real Groq completion — this sandbox's network allowlist doesn't
include `api.groq.com`, confirmed via a `PermissionDeniedError` from the SDK
itself (not an auth/key error). The retry/fallback error-handling path was
exercised live instead and behaved exactly as designed.

## Backend (Milestone 2)
- FastAPI app, async SQLAlchemy 2.0 models mirroring `schema.sql` exactly
  (verified column-by-column against a live reflected DB — zero drift).
- JWT auth (OAuth2 password flow, works with Swagger's Authorize button) +
  4-role RBAC (`admin`, `executive`, `analyst`, `viewer`) enforced via a
  `require_roles()` dependency.
- Generic `CRUDService` + `build_crud_router()` factory power 11 of the 13
  resource routers (departments, employees, projects, suppliers, inventory,
  orders, budgets, revenue, cloud-usage, kpis, knowledge-documents, reports).
  Scenarios and simulations have hand-written routers because they carry real
  business logic (ownership attribution, scenario-type validation, FK
  existence checks) that doesn't fit the generic CRUD shape.
- Consistent JSON error envelope (`{"error": {"code","message","details"}}`)
  for validation errors (422), not-found (404), conflicts/integrity (409),
  auth failures (401/403), and unhandled exceptions (500).
- Structured JSON logging (one line per request: method, path, status,
  duration, request id) + audit log rows written for every mutating action.
- 71 routes, live-tested end-to-end against a real Postgres instance:
  register/login/RBAC-deny/RBAC-allow, full scenario→simulation lifecycle,
  pagination, PATCH/DELETE, duplicate-constraint → 409, FK-restrict → 409,
  malformed JWT → 401, weak password → 422, password never appears in any
  response body.
- No Alembic migration chain generated yet — `infra/schema.sql` remains the
  single source of truth (matches how the Docker Compose init script applies
  it). Revisit if the schema needs to evolve after data already exists in a
  deployed environment.

## AI layer (Milestone 3)
- **Shared Groq client**: one `AsyncGroq` instance (`app/ai/groq_client.py`), cached,
  used by all 7 agents. `call_structured()` tries strict JSON-schema structured
  output first, falls back to JSON-object mode with the schema embedded in the
  prompt if the model/account doesn't support schema mode. Transient errors
  (rate limit, timeout, connection drop, 5xx) retry with exponential backoff
  (2 retries, 1.5s base) before falling through — non-transient errors
  (malformed request, auth) are not retried.
- **Shared state** (`app/ai/state.py`): flat `TypedDict`, one optional key per
  agent's output. Adding a new agent later = one new module + one new key +
  one line in the registry; no existing agent's code changes.
- **7 agents** (`app/ai/agents/`): planner, data_intelligence, knowledge,
  simulation, risk_assessment, optimization, executive_report. Each is a pure
  `async run(state) -> dict` function with its own system prompt and its own
  Pydantic structured-output schema (`app/ai/schemas.py`) — independently
  testable with no database or graph involved.
- **Graph** (`app/ai/graph.py`): `AGENT_REGISTRY` list drives both node
  registration and edge wiring — sequential today, but nothing about
  `add_node`/`add_edge` prevents branching/parallel agents being added later
  via LangGraph's normal primitives. Nodes are wrapped (not the agent modules
  themselves) to persist `AgentRun` rows, keeping persistence out of agent logic.
- **RAG** (`app/ai/rag_service.py`): ChromaDB client pinned to `0.5.20` to
  match the Docker Compose server exactly (caught a client/server major-version
  mismatch during setup — unpinned installs a `1.5.x` client that wouldn't
  speak the same protocol as the `0.5.20` server). `query()` never raises —
  returns `[]` on an empty or unreachable collection — so the Knowledge Agent
  always runs, "RAG-ready" without requiring documents to already be ingested.
  `ingest_document()` exists for when a real upload flow is built later.
- **Orchestrator** (`app/services/simulation_orchestrator.py`): pulls a real
  operational snapshot from Postgres (department count, supplier reliability,
  low-stock items, delayed/pending orders, budget totals, recent KPIs) so
  agents reason over actual data, not invented numbers. Commits after every
  `AgentRun` write (not just once at the end) — the architecture-review fix
  from the start of Milestone 3, so progress is visible to other requests
  while a simulation is still running. On any failure, marks the simulation
  `failed` with a clear reason and returns it normally (200, not 500) — a
  failed agent run is an inspectable result, not a server error.
- **Endpoint**: `POST /api/v1/simulations/{id}/run` triggers the pipeline
  synchronously within the request; guards against re-running a
  `running`/`completed` simulation (409).

### Bug found and fixed during Milestone 3 (pre-existing, from Milestone 2)
Every `datetime` column across all 6 model files was left to SQLAlchemy's
default type inference, which produces `TIMESTAMP WITHOUT TIME ZONE` — but
`schema.sql` defines every one of them as `TIMESTAMPTZ`. This was invisible
in Milestone 2 because nothing had yet written a Python-side timezone-aware
datetime into a nullable timestamp column (only `server_default=func.now()`
was exercised, which is server-side and always matches). The orchestrator's
`datetime.now(timezone.utc)` assignment surfaced it immediately as an
`asyncpg.exceptions.DataError`. Fixed by adding `DateTime(timezone=True)`
explicitly to all 29 affected columns across `audit.py`, `core.py`,
`finance.py`, `knowledge.py`, `supply_chain.py`, `twin.py`. Re-verified
against the live database after the fix — see CHANGELOG for the full
before/after test.

## Frontend (Milestone 4 — foundation + first page)
- **Stack matches the README's committed plan exactly**: Vite + React 19 +
  TypeScript + Tailwind, `react-router-dom`, Axios, Recharts, `lucide-react`,
  `framer-motion` installed (not yet used — reserved for page-transition
  polish once more pages exist).
- **Design system**: a deliberate "control room" token set in
  `tailwind.config.js` (deep slate background; signal-amber for agent/
  attention states; twin-cyan for simulation/data; risk-coral for risk),
  Space Grotesk + IBM Plex Sans/Mono typography — chosen against the generic
  cream/serif and near-black/single-accent SaaS defaults, grounded in the
  actual product (an always-on multi-agent decision pipeline, not a
  marketing site).
- **`lib/api.ts`**: one shared Axios instance, JWT bearer interceptor, 401
  handling, and an error-envelope unwrapper matching the backend's
  `{error: {code, message, details}}` shape exactly.
- **`types/index.ts`**: hand-checked against every relevant
  `backend/app/schemas/*.py` file field-for-field, not written from memory.
- **Auth**: `hooks/useAuth.tsx` implements the OAuth2 password-flow form the
  backend's `/auth/login` expects (`username`/`password` fields, username =
  email), restores session via `/auth/me` on load, `ProtectedRoute` redirects
  unauthenticated users to `/login`.
- **Signature element**: the Landing page's hero is a live SVG schematic of
  the actual 7-agent pipeline, generated from the same agent name/order data
  as `backend/app/ai/graph.py`'s `AGENT_REGISTRY` — not a generic diagram.
- **Executive Dashboard** is the first page wired to real data: parallel
  requests to `/departments`, `/suppliers`, `/inventory`, `/orders`,
  `/budgets`, `/kpis`, `/simulations`, with the same category of aggregates
  (department count, avg supplier reliability, low-stock count, delayed/
  pending orders, budget utilization) the backend's own
  `simulation_orchestrator.py` computes — a Recharts KPI chart and recent-
  simulations list round it out.
- **Everything else in Milestone 4's scope** (Scenario Simulator, Digital
  Twin Workspace, Business Insights, Knowledge Base, Agent Activity, History,
  Reports, Settings) is a real route behind real auth, rendering an explicit
  `ComingSoon` placeholder — honest about state, not a broken link.
- Verified live: `tsc -b` (zero errors), `vite build` (succeeds), `oxlint`
  (zero errors, two benign co-located-export warnings).
- shadcn/ui itself isn't wired in yet; `components/ui` primitives follow the
  same `cn()`/tailwind-merge convention so adopting real shadcn/ui later is
  additive, not a rewrite.

## Frontend (Milestone 4 — remainder shipped this session)
Picked up exactly where the prior session stopped (foundation + Landing/Login/
Executive Dashboard only) and built the remaining 8 routes, replacing every
`ComingSoon` placeholder with a real page against the live API — no backend
changes were needed or made.

- **Scenario Simulator** (`/simulator`) — create a scenario (name, one of the
  8 `scenario_type`s, freeform JSON `input_parameters`), pick any scenario and
  launch it: creates a `Simulation` row, calls
  `POST /simulations/{id}/run`, and polls `GET /simulations/{id}` +
  `GET /simulations/{id}/agent-runs` every 1.2s so the 7-node trace panel
  fills in as each agent finishes, not just on final completion. Result panel
  surfaces `business_impact_summary`, revenue/cost impact, risk score,
  operational health, and recommendations once the run lands.
- **Digital Twin Workspace** (`/twin`) — the live snapshot view: supplier
  reliability (sorted worst-first), low-stock items, open (pending/delayed)
  orders, and departments — deliberately the same category of aggregates
  `simulation_orchestrator.py` computes server-side, so this page is a
  legible preview of exactly what the Data Intelligence agent reasons over.
- **Business Insights** (`/insights`) — KPI trend line, revenue-by-period
  bar chart, cloud-cost-by-provider line chart, all from `/kpis`, `/revenue`,
  `/cloud-usage`.
- **Knowledge Base** (`/knowledge`) — register + list `knowledge-documents`
  metadata rows (title/doc_type/source_path), with an ingested/pending badge
  driven by `ingested_at`. Honest about scope: actual ingestion into ChromaDB
  is the existing Milestone 3 `rag_service.ingest_document()` path, not
  reimplemented here.
- **Agent Activity** (`/agent-activity`) — browse any past simulation and
  inspect its full 7-agent trace after the fact (same trace UI as the
  Simulator, without the launch controls).
- **History** (`/history`) — combined, most-recent-first list of every
  scenario and every simulation run.
- **Reports** (`/reports`) — list existing `Report` rows and generate a new
  one (title, format, optional attached completed simulation) via `/reports`.
- **Settings** (`/settings`) — deliberately *not* padded with fake editable
  fields: shows the real `/auth/me` profile (name, email, role, active
  status) and a sign-out action, with an explicit note that profile editing
  isn't available because the backend has no user-update endpoint yet.
- Reused existing conventions rather than inventing new ones: the shared
  `AGENT_LABELS` map now lives in and is exported from `PipelineSchematic.tsx`
  (previously private) so the Simulator and Agent Activity traces use the
  exact same agent display names as the Landing page's schematic; a new
  `components/ui/Field.tsx` (`Label`/`Input`/`Select`/`TextArea`) factors out
  the input styling `Login.tsx` had inlined, used by every new form.
- `types/index.ts` extended: full field sets for `Department`, `Supplier`,
  `InventoryItem`, `Order`, `Budget`, `BusinessKPI` (previously dashboard-only
  subsets), plus new `RevenueRecord`, `CloudUsage`, `KnowledgeDocument`,
  `Report` types and the write-payload types the new create-forms POST —
  all hand-checked against the corresponding `backend/app/schemas/*.py`
  files, matching how `types/index.ts` was originally built.
- Verified live: `tsc -b` (zero errors), `vite build` (succeeds), `oxlint`
  (zero errors; 3 benign co-located-export warnings — same category flagged
  in the original Milestone 4 foundation, now also covering the newly
  exported `AGENT_LABELS` and reused `statusTone`/`useAuth`).
- No backend or database changes in this session — Milestones 1-3 were not
  touched, per the "don't re-review, only fix bugs found while implementing
  new functionality" instruction; no such bug surfaced.

## Environment currently provisioned in this workspace
- PostgreSQL 16 installed and running locally (service, not container) — used to
  actually execute and validate `infra/schema.sql`, and will be reused to run
  live integration checks against the FastAPI backend in Milestone 2.
- `infra/docker-compose.yml` remains the deliverable for your machine (Postgres +
  ChromaDB), the local install here is purely a verification harness.
- Note: this sandbox kills background processes (Postgres service, uvicorn)
  between tool calls — each verification run restarts both in a single shell
  session. Not a concern on your machine (real services/containers persist
  normally).

## Database
- 17 tables across 9 domains (identity, org structure, supply chain, finance/KPI,
  digital twin scenarios+simulations, agent execution traces, RAG documents,
  reports, audit log).
- Single source of truth per concept (e.g., budget figures live only in `budgets`,
  not duplicated on `departments`).
- `updated_at` + trigger applied consistently to every table with mutable state
  (users, budgets, inventory_items, orders, simulations, agent_runs).
- Schema has been executed against a live Postgres instance and verified
  end-to-end (including FK cascade behavior), not just read for syntax.

## Known deferred decisions
- Groq API key required before Milestone 3 can begin (per user instruction).
- Railway deployment credentials required before Milestone 5 deploy step.

## Architecture conventions established (keep consistent going forward)
- All tables: `id UUID PRIMARY KEY DEFAULT uuid_generate_v4()`, snake_case naming.
- Enum-like fields use `VARCHAR` + `CHECK (... IN (...))`, not Postgres native
  ENUM types (keeps migrations additive/cheap).
- FK `ON DELETE` policy: `RESTRICT` for master-data references (departments,
  suppliers), `CASCADE` for owned child records (budgets, simulations,
  agent_runs), `SET NULL` for "created/uploaded by" attribution fields (must be
  nullable — this contradiction was Milestone 1's one real bug, now fixed).
