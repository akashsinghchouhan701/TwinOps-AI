# CHANGELOG.md — TwinOps AI

## [Unreleased] — Milestone 5 started: backend test suite + README refresh

### Added
- `backend/tests/` — a `pytest` + `httpx.AsyncClient` suite (39 tests across
  5 files: `test_health.py`, `test_auth.py`, `test_crud_resources.py`,
  `test_scenarios_and_simulations.py`, `test_validation.py`, plus
  `conftest.py` for fixtures). Runs the FastAPI app in-process via
  `ASGITransport` against a real, disposable Postgres database (not SQLite —
  several models use Postgres-only `JSONB`/`UUID` dialect types); per-test
  isolation via a SQLAlchemy 2.0 `join_transaction_mode="create_savepoint"`
  session so the app's own internal commits don't leak between tests.
  Includes a **regression test** for the Milestone 2 `CRUDService.update()`
  null-PATCH bug. Full coverage list in `backend/README.md`.
- `backend/requirements-dev.txt`, `backend/pytest.ini`.
- `backend/README.md`: new "Running tests" section (one-time test-DB setup,
  run commands, `TEST_DATABASE_URL` override, coverage summary, explicit
  list of what's intentionally not covered).
- Root `README.md`: replaced the stale Milestone-1-only status line/layout
  with an accurate Milestone 1-5 status table and current repo layout;
  flagged `backend/app/agents/` as an inert leftover from the original
  Milestone 1 planning layout (the real agents live in
  `backend/app/ai/agents/`, built there in Milestone 3) rather than quietly
  leaving a misleading path in the docs.

### Known limitation — explicitly blocked
- **The new test suite has not been executed in this sandbox.** No outbound
  network access here (`pip install fastapi` fails with "no matching
  distribution found" — confirmed) and no local Postgres instance (`which
  psql`/`pg_ctl` both empty — confirmed), so nothing could actually be
  installed or connected to. Test files were written by reading the actual
  route/service/model code first (not from memory) and syntax-checked with
  `python3 -m py_compile`, but that is a weaker claim than "verified live,"
  which is the bar this project has held itself to in every prior milestone.
  **Action needed on your side**: `pip install -r requirements.txt -r
  requirements-dev.txt && pytest` from a machine/CI with normal network
  access and a Postgres instance (the existing `infra/docker-compose.yml`
  Postgres service works — just also create a separate `twinops_test`
  database per `backend/README.md`), then report back anything that fails.
- Railway deployment still blocked pending your login/credentials, as noted
  since Milestone 1.

## [Unreleased] — Milestone 4 frontend completed

### Added
- 8 new pages, replacing every remaining `ComingSoon` placeholder with a real
  page against the live backend: Scenario Simulator, Digital Twin Workspace,
  Business Insights, Knowledge Base, Agent Activity, History, Reports,
  Settings. See PROJECT_STATE.md's "Frontend (Milestone 4 — remainder shipped
  this session)" section for what each one does and which endpoints it uses.
- `frontend/src/components/ui/Field.tsx` — shared `Label`/`Input`/`Select`/
  `TextArea` primitives, factoring out styling that `Login.tsx` had inlined,
  so every new form shares one visual language instead of re-hand-rolling it.
- `AGENT_LABELS` (agent name → display label) promoted from a private
  constant inside `PipelineSchematic.tsx` to a named export, reused by the
  Scenario Simulator's live trace panel and the Agent Activity page instead
  of redefining the same map twice.
- `types/index.ts`: full field sets for `Department`, `Supplier`,
  `InventoryItem`, `Order`, `Budget`, `BusinessKPI` (previously trimmed to
  just the fields the dashboard used); new `RevenueRecord`, `CloudUsage`,
  `KnowledgeDocument`, `Report` types; write-payload types for every new
  create-form. All hand-checked against `backend/app/schemas/*.py`.

### Verified live (this session)
- `tsc -b`: zero errors.
- `vite build`: succeeds (single ~731kB JS chunk post-minification; the
  build's own chunk-size warning suggests route-based code-splitting later,
  not addressed here since it's a performance nicety, not a Milestone 4
  scope item).
- `oxlint`: zero errors; 3 "fast-refresh only works when a file only exports
  components" warnings, the same benign category already present in the
  Milestone 4 foundation, now also covering `AGENT_LABELS`, `statusTone`,
  and `useAuth`'s co-located exports.
- No backend, database, or AI-layer files were touched in this session, and
  no bug was found in them while building the frontend against their
  existing contracts.

## [Unreleased] — Milestone 3 review session + Milestone 4 frontend foundation

### Fixed — review pass across Milestones 1-3
- **`CRUDService.update()` silently dropped explicit `null` values**
  (`backend/app/services/base_service.py`): the generic PATCH path did
  `if value is not None: setattr(...)`, so a client explicitly sending
  `{"field": null}` to clear a nullable column (e.g. `EmployeeUpdate.department_id`
  to unassign an employee from a department) was silently ignored — the field
  never changed and the response looked successful. Root cause: the filtering
  was redundant with (and fought against) `payload.model_dump(exclude_unset=True)`
  already done by the one caller, `build_crud_router`'s `update_item` — "not
  provided" was already handled upstream, so filtering `is not None` here only
  ever discarded a real, explicit intent to null a field. Fixed by removing the
  redundant filter; `update()` now applies every key present in the (already
  pre-filtered) dict it's given. Verified with a live in-memory SQLite
  round-trip: `PATCH {owner_id: null}` now actually clears the column, and a
  separate `PATCH {name: "bar"}` on the same row still leaves the untouched
  field alone — both the fix and the "don't regress partial-update semantics"
  concern confirmed together, not just the happy path.
- No other functional bugs found. Re-checked: all 29 previously-fixed
  timezone columns still explicit (`grep` for bare `Mapped[datetime]` with no
  `DateTime(timezone=True)` — zero matches), `ExecutiveReportOutput` field
  names vs. `simulation_orchestrator.py`'s `report[...]` access (exact match,
  no `KeyError` risk), CHECK-constraint value sets in `schema.sql` vs.
  `SCENARIO_TYPES`/`AGENT_NAMES` in `models/twin.py` (exact match).

### Verified live (this session)
- Fresh venv, full dependency install (including pinned `chromadb==0.5.20`,
  skipping `sentence-transformers`' heavier deps since they're not imported
  eagerly): `app.main` imports cleanly with **no** modifications needed.
- `build_graph()` compiles; node topology confirmed identical to the
  Milestone 3 record: `__start__ -> planner -> data_intelligence ->
  knowledge -> simulation -> risk_assessment -> optimization ->
  executive_report -> __end__`.
- `rag_service.query()` against an unreachable ChromaDB host: confirmed
  returns `[]` without raising (logs a warning), so the Knowledge Agent still
  runs with zero infrastructure.
- Ran the Planner agent directly against the real Groq key provided this
  session: `call_structured()`'s fallback logic executed exactly as designed
  — JSON-schema mode attempt failed, logged a warning, fell through to
  JSON-object mode, which also failed, then raised a clean, specific
  exception rather than hanging or returning garbage.

### Known limitation — still blocked, different reason than before
- **The real LLM call itself is blocked by this sandbox's network egress
  allowlist**, which does not include `api.groq.com` (confirmed via a
  `PermissionDeniedError: Host not in allowlist` from the `groq` SDK, not an
  auth or key-validity error). This is an environment restriction on this
  review session, not a defect in the code and not a problem with the key
  you provided. **Action needed on your side**: run
  `POST /api/v1/simulations/{id}/run` against a real Postgres + this Groq
  key from a machine/environment with normal internet access (e.g. your
  local machine or the eventual Railway deployment) to get real agent output
  and true pipeline timing — that step genuinely cannot be done from here.

## Milestone 4 — Frontend foundation (this session)

### Added
- Vite + React 19 + TypeScript scaffold in `frontend/`, matching the
  `src/{components/{ui,layout,dashboard,simulator,twin},pages,hooks,lib,types}`
  layout committed back in Milestone 1's `README.md`.
- Tailwind design tokens (`tailwind.config.js`): a "control room" palette
  (deep slate background, signal-amber for agent/attention states, twin-cyan
  for simulation/data, risk-coral for risk/alerts) and a Space
  Grotesk/IBM Plex Sans/IBM Plex Mono type system — chosen deliberately
  against the generic cream/serif or near-black/single-accent SaaS defaults,
  and grounded in the actual subject (instrumentation/mission-control framing
  for an "always-on decision pipeline" product, not decoration).
- `lib/api.ts`: shared Axios instance, JWT request interceptor, 401 handling,
  and a helper that unwraps the backend's `{error: {code, message, details}}`
  envelope into a display-ready string.
- `types/index.ts`: TypeScript types mirroring `backend/app/schemas/*.py`
  field-for-field (checked against the actual schema files, not memory).
- `hooks/useAuth.tsx`: auth context — login via the OAuth2 password-flow form
  fields the backend expects, session restore against `/auth/me`, logout.
- Layout: `Sidebar` (9 nav items matching the remaining TASKS.md scope),
  `TopBar`, `AppShell`, `ProtectedRoute`.
- Hand-rolled `components/ui` primitives (`Button`, `Card`, `Badge`) using
  the same `cn()`/tailwind-merge convention shadcn/ui uses, so swapping in
  real shadcn components later is additive, not a rewrite.
- **Landing page** — signature element is a live SVG schematic of the actual
  7-agent pipeline order read from `AGENT_REGISTRY`'s real names (not a
  generic hero graphic), with a pulse animation along the connecting line.
- **Login page**.
- **Executive dashboard** — first real data page: pulls live
  departments/suppliers/inventory/orders/budgets/KPIs/simulations from the
  actual backend, computes the same kind of aggregates
  `simulation_orchestrator.py` computes server-side (department count, avg
  supplier reliability, low-stock count, delayed/pending orders, budget
  utilization), a Recharts KPI bar chart, and a recent-simulations list.
- `pages/ComingSoon.tsx`: an honest "not built yet" placeholder (not a broken
  route) wired up for every Milestone 4 page not yet implemented, so
  navigation is truthful about project state at every point.

### Verified live
- `tsc -b` — zero type errors.
- `vite build` — production build succeeds (one non-blocking bundle-size
  warning, expected pre-code-splitting at this stage).
- `oxlint` — 0 errors (2 benign fast-refresh warnings about co-located
  helper exports, not correctness issues).

### Deliberately deferred
- shadcn/ui itself isn't wired in yet (hand-rolled primitives cover the
  Milestone-4-so-far surface); swapping in real shadcn/ui + Framer Motion
  page-transitions is additive whenever it's prioritized.
- Scenario Simulator, Digital Twin Workspace, Business Insights, Knowledge
  Base, Agent Activity, History, Reports, Settings — all still
  `ComingSoon` placeholders behind real, working routes/auth. Foundation
  (routing, auth, API client, design system) is done; each of these is now a
  matter of building one page against endpoints that already exist.



## Milestone 3 — AI Layer

### Added
- `app/ai/groq_client.py`: single shared `AsyncGroq` client + `call_structured()`
  helper (JSON-schema structured output, JSON-object fallback, retry with
  exponential backoff on transient errors).
- `app/ai/state.py`: shared `AgentState` TypedDict.
- `app/ai/schemas.py`: Pydantic structured-output schema per agent.
- `app/ai/agents/`: 7 agent modules (planner, data_intelligence, knowledge,
  simulation, risk_assessment, optimization, executive_report), each a pure
  `async run(state) -> dict`.
- `app/ai/rag_service.py`: ChromaDB wrapper for the Knowledge Agent.
- `app/ai/graph.py`: LangGraph pipeline built from an extensible agent registry.
- `app/services/simulation_orchestrator.py`: gathers real operational data
  from Postgres, runs the graph, persists `AgentRun` rows incrementally,
  writes the Executive Report output back onto the `Simulation` record.
- `POST /api/v1/simulations/{id}/run` endpoint.

### Fixed during self-review
- **Pre-existing timezone bug (from Milestone 2)**: every `datetime` column
  across all 6 model files used bare `mapped_column()` with no explicit type,
  which SQLAlchemy defaults to `TIMESTAMP WITHOUT TIME ZONE` — but
  `schema.sql` defines every one of them as `TIMESTAMPTZ`. Invisible in
  Milestone 2 because nothing had written a Python-side timezone-aware
  datetime into a nullable timestamp column yet. Surfaced immediately as an
  `asyncpg.exceptions.DataError` the first time the orchestrator set
  `started_at = datetime.now(timezone.utc)` on a live request. Fixed by
  adding `DateTime(timezone=True)` explicitly to all 29 affected columns.
  Reproduced the failure first (500 error, full traceback captured), applied
  the fix, then re-ran the identical request and confirmed a clean 200 with
  correct data — not just "added the fix and assumed it worked."
- **ChromaDB client/server version mismatch**: an unpinned `pip install
  chromadb` pulled client `1.5.9`, a major-version jump from the `0.5.20`
  server already pinned in `docker-compose.yml` — these do not speak the
  same wire protocol. Pinned the client to `chromadb==0.5.20` to match.
  Caught before ever making a real request, by checking `pip show` output
  against the docker-compose file rather than assuming versions matched.
- **Guessed dependency versions replaced with tested ones**: initial
  `requirements.txt` entries for `groq`/`langgraph`/`langchain-core` were
  written from memory before verifying what actually installs; corrected to
  the versions that were actually installed and tested (`groq==1.5.0`,
  `langgraph==1.2.9`, `langchain-core==1.4.9`).

### Verified live (not just read/reasoned about)
- App imports cleanly with all Milestone 3 dependencies installed.
- LangGraph pipeline compiles; node topology confirmed
  (`__start__ -> planner -> data_intelligence -> knowledge -> simulation -> risk_assessment -> optimization -> executive_report -> __end__`).
- Full request-to-database round trip against live Postgres: register, login,
  create scenario, queue simulation, call `/run`.
- **Before the timezone fix**: reproduced a real 500 error with full
  traceback.
- **After the timezone fix**: identical request now returns `200` with
  `status: "failed"` and a clear, specific error message
  (`"Simulation failed: GROQ_API_KEY is not set..."`) — proving the
  no-key path fails gracefully as designed, not just that the bug is gone.
- `agent_runs` table confirmed populated correctly even on failure: the
  `planner` row shows `status: "failed"`, correct `started_at`/`completed_at`
  timestamps, `sequence_order: 0` — proving per-step persistence works for
  both the success and failure paths.
- RAG layer confirmed to degrade gracefully: queried `rag_service.query()`
  against a ChromaDB server that isn't running in this environment at all
  (no Docker available in the sandbox) — returned `[]` without raising,
  proving the Knowledge Agent can run with zero infrastructure, not just
  zero documents.
- Repo-wide grep confirms no hardcoded API keys anywhere; `GROQ_API_KEY` is
  read only from environment/`.env`, and `.env` is gitignored.
- `pip check`: no broken requirements after adding the Milestone 3 dependencies.

### Known limitation — explicitly blocked
- **No live LLM call has been made yet.** Every agent's actual output
  quality, the real behavior of Groq's JSON-schema mode for
  `llama-3.3-70b-versatile`, and true end-to-end pipeline timing are all
  unverified pending a real `GROQ_API_KEY`. Everything documented above as
  "verified" is the structural/error-handling path — real generation
  testing is the next step once the key is provided.

## Milestone 2 — Backend

### Added
- FastAPI app with 71 registered routes across 13 resource groups + auth.
- Async SQLAlchemy 2.0 models for all 17 tables, matching `schema.sql` exactly.
- JWT auth (OAuth2 password flow) + role-based authorization (4 roles).
- Generic `CRUDService`/`build_crud_router()` for straightforward resources;
  hand-written services for scenarios/simulations where business logic
  (ownership, type validation, FK checks) doesn't fit the generic shape.
- Structured JSON logging, consistent error envelope, audit logging on every
  mutating action.

### Fixed during self-review
- **Missing dependency**: `pydantic[EmailStr]` requires `email-validator`,
  which wasn't in `requirements.txt` — app failed to import until added.
  Caught immediately by actually importing the app rather than assuming.
- **Reserved attribute collision**: `AuditLog.metadata` would have shadowed
  SQLAlchemy's `Base.metadata` (the schema registry) had it been named
  directly on the model. Used `audit_metadata` as the Python attribute name
  with `mapped_column("metadata", ...)` to keep the actual Postgres column
  name unchanged. Caught before it ever became a runtime bug.
- **Verification harness artifact**: initial live-DB testing failed with
  `permission denied for table users` — root cause was that `schema.sql` had
  been applied by the `postgres` superuser in this sandbox rather than by
  `twinops`, so the app role lacked privileges. Not a defect in the shipped
  files — Docker Compose's real init-script flow runs `schema.sql` as
  `POSTGRES_USER` (`twinops`) natively. Fixed the harness with explicit
  GRANTs and documented the distinction so it isn't mistaken for a shipped bug.

### Verified live (not just read/reasoned about)
- Register → login → JWT → `/auth/me`.
- RBAC: `viewer` blocked from writes (403), still allowed reads (200); no
  token rejected (401); malformed token rejected (401).
- Full scenario → simulation lifecycle (`queued` status, correct FK linkage).
- Invalid `scenario_type` rejected (409); duplicate email rejected (409);
  duplicate department name rejected via DB `UNIQUE` constraint (409);
  deleting a supplier with dependent inventory rejected via FK `RESTRICT`
  (409); weak password (<8 chars) rejected at the schema layer (422).
- PATCH, pagination (`limit`/`offset`), and DELETE all confirmed against live
  data; `audit_logs` table confirmed populated correctly for every mutation.
- Password hash never appears in any API response body.
- OpenAPI schema generation confirmed (33 paths, 56 component schemas) —
  this specifically exercises the generic `Page[T]` model, which is the part
  most likely to break silently.

### Known, deliberate gaps (hackathon scope — flagging, not fixing now)
- No refresh-token flow; access tokens are long-lived (24h) instead. Fine for
  a judged demo window, would need real rotation for production.
- No rate limiting on `/auth/login` (brute-force exposure). Acceptable for
  hackathon scope; would add before any real deployment.
- No Alembic migration chain — `schema.sql` is the single source of truth,
  consistent with the Docker Compose init-script approach already shipped.

## Milestone 1 review — fixes applied

### Fixed
- **schema.sql**: `scenarios.created_by` was declared `NOT NULL` while also
  having `ON DELETE SET NULL` — a contradictory constraint that would throw a
  not-null violation the first time a referenced user was deleted. Verified
  the failure mode and the fix against a live Postgres instance. Column is now
  nullable.
- **schema.sql**: removed `departments.budget` scalar column, which duplicated
  the `budgets` table (allocated/spent per fiscal period) and created two
  disagreeing sources of truth for the same concept.
- **schema.sql**: removed 3 redundant indexes (`idx_users_email`,
  `idx_inventory_sku`, `idx_kpi_period_name`) that duplicated indexes already
  created implicitly by `UNIQUE` constraints on the same columns.
- **schema.sql**: added `updated_at` (+ trigger) to `budgets`,
  `inventory_items`, `orders`, `simulations`, `agent_runs` — all tables with
  state that mutates after creation (status transitions, quantity changes,
  spend tracking). Previously only `users` had this.
- **schema.sql**: added missing `created_at` to `budgets`, which was the only
  table missing it.
- **docker-compose.yml**: pinned `chromadb/chroma` to `0.5.20` instead of
  `:latest`, for reproducibility on judging day.

### Verified
- Full schema executed against a live local Postgres 16 instance — all 17
  tables, all indexes, all 6 triggers created with zero errors.
- FK cascade behavior for the `created_by` fix confirmed end-to-end (insert
  scenario → delete owning user → scenario survives with `created_by = NULL`).

### Not changed (considered, rejected)
- Table naming inconsistency (`revenue_records` vs `cloud_usage` vs
  `business_kpis`) is stylistic, not functional. Left as-is rather than
  churn a working schema over naming taste.
