# TwinOps AI — Backend

FastAPI service for the digital twin platform. Milestone 2 scope: REST API,
auth, RBAC, CRUD, Swagger. No AI/LangGraph yet (Milestone 3).

## Run it locally

```bash
# 1. Start Postgres + ChromaDB
cd infra
docker compose up -d

# 2. Set up the backend
cd ../backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# .env already points at the docker-compose Postgres by default — no edits needed
# unless you changed credentials in docker-compose.yml.

# 3. Run the API
uvicorn app.main:app --reload --port 8000
```

## Verify it's working

```bash
# Health check
curl http://localhost:8000/health
# -> {"status":"ok","environment":"development"}

# Interactive API docs (also lets you click "Authorize" and test with a real JWT)
open http://localhost:8000/docs
```

### Smoke test the full auth + RBAC + digital-twin flow

```bash
BASE=http://localhost:8000/api/v1

# Register
curl -X POST $BASE/auth/register -H "Content-Type: application/json" \
  -d '{"email":"admin@twinops.ai","password":"SecurePass123","full_name":"Admin","role":"admin"}'

# Login (note: form-encoded, "username" field holds the email — this is what
# lets Swagger's built-in Authorize button work out of the box)
TOKEN=$(curl -s -X POST $BASE/auth/login \
  -d "username=admin@twinops.ai&password=SecurePass123" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# Authenticated request
curl $BASE/auth/me -H "Authorization: Bearer $TOKEN"

# Create a scenario + queue a simulation
SCEN_ID=$(curl -s -X POST $BASE/scenarios -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Supplier delay 10 days","scenario_type":"supplier_delay","input_parameters":{"days":10}}' \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['id'])")

curl -X POST $BASE/simulations -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d "{\"scenario_id\":\"$SCEN_ID\"}"
# -> status: "queued" (the AI agents that move it to "completed" arrive in Milestone 3)
```

All of the above has already been run end-to-end against a live Postgres
instance during development — see `CHANGELOG.md` for the full list of what
was verified (RBAC allow/deny, constraint violations, pagination, etc.).

## Running tests

The Milestone 5 test suite (`tests/`) runs against a real, disposable Postgres
database — never against SQLite (several models use Postgres-only `JSONB`/
`UUID` column types that don't compile on SQLite's DDL compiler) and never
against your dev `twinops` database.

```bash
# One-time setup: create a separate test database (reuses the same
# Postgres server/credentials docker-compose already gives you)
docker exec -it $(docker compose -f ../infra/docker-compose.yml ps -q postgres) \
  psql -U twinops -c "CREATE DATABASE twinops_test;"

# Install test dependencies alongside the app's own
pip install -r requirements.txt -r requirements-dev.txt

# Run the suite
pytest
```

By default the suite points at
`postgresql+asyncpg://twinops:twinops_dev_password@localhost:5432/twinops_test`
(matching the docker-compose credentials). Override with `TEST_DATABASE_URL`
if your setup differs:

```bash
TEST_DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/twinops_test pytest
```

Tables are created once per test session directly from the SQLAlchemy models
(`Base.metadata`, the same source of truth the app itself runs against) and
dropped afterward. Each test runs inside its own rolled-back transaction, so
tests never leak data into each other and can run in any order.

`GROQ_API_KEY` is deliberately left unset for the whole suite — this is
intentional, not an oversight: it means simulation-run tests exercise the
real, designed-for graceful-failure path (`200` + `status: "failed"`)
documented in `PROJECT_STATE.md`, rather than needing a live LLM call or a
mocked one. What the test suite does **not** cover — and what still needs a
real Groq key in an unrestricted-network environment before trusting agent
output quality — is the actual content/quality of a successful agent run;
see `PROJECT_STATE.md`'s Milestone 3 notes for that known gap.

### What's covered
- Auth: register (incl. duplicate email / weak password / invalid role),
  login (incl. wrong password / unknown email), `/auth/me`, malformed-token
  rejection.
- Generic CRUD factory (via departments/employees as representative
  resources): create/list/get/patch/delete, 404, duplicate-constraint 409,
  FK-restrict 409, pagination — plus a **regression test** for the Milestone
  2 `CRUDService.update()` null-handling bug (see `CHANGELOG.md`), so it
  can't silently reappear.
- RBAC: viewer read-only, analyst write-but-not-delete, unauthenticated 401.
- Scenarios/simulations: creation, invalid `scenario_type` 409, the
  `/run` endpoint's graceful-failure path, the re-run guard (409), and
  per-step `AgentRun` persistence surviving a failed run.
- Field-level validation (range/required-field 422, FK-violation 409) on a
  couple of resources as a representative sample, not resource-by-resource.

### What's intentionally not covered here
- A real Groq LLM call (see above).
- Frontend tests (no test runner is currently wired into the Vite project;
  flagging as a gap rather than adding one silently — let us know if you
  want Vitest/RTL added as part of Milestone 5).
- Load/performance testing.

## Project layout
See the root `README.md` for the full repo layout and architecture notes.

## Roles
`admin`, `executive`, `analyst` can create/update most resources. `viewer` is
read-only. Deletes are restricted to `admin` by default (see `delete_roles`
in `app/api/v1/entities.py` if you need to loosen this for the demo).
