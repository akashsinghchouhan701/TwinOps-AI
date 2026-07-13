"""
Shared pytest fixtures for the TwinOps AI backend test suite.

Design notes (read before adding new tests):

- **Real Postgres, not SQLite.** Several models use Postgres-specific dialect
  types (`JSONB`, `UUID`) that don't compile against SQLite's DDL compiler, and
  the app's CHECK constraints / FK cascade behavior are part of what we're
  actually testing. So this suite talks to a real, separate `twinops_test`
  Postgres database (never the dev `twinops` database) — same engine as
  production, just a disposable one. See backend/README.md's "Running tests"
  section for the one-time `CREATE DATABASE twinops_test;` setup step.
- **Environment variables are set before any `app.*` import.** `app.core.config`
  caches `Settings` at import time via `@lru_cache`, and several modules
  (`app.db.session`, `app.core.security`) read `get_settings()` at module load.
  So the test DB URL and a test JWT secret must be in `os.environ` *before*
  `app.main` (or anything importing it) is ever imported — that's why this
  happens at the very top of the file, ahead of the `app.*` imports below.
- **Per-test isolation via SAVEPOINT, not full drop/recreate.** Tables are
  created once for the whole test session. Each test gets its own outer
  transaction + a SQLAlchemy 2.0 "join_transaction_mode=create_savepoint"
  session, so the app code's own internal `session.commit()` (in
  `app.db.session.get_db`) only releases a savepoint instead of really
  committing — the outer transaction is rolled back after every test, so
  tests never see each other's data and never need to be run in a specific
  order.
- **GROQ_API_KEY is deliberately left unset** so any test that exercises
  `POST /simulations/{id}/run` exercises the real, designed-for
  graceful-failure path (200 + `status: "failed"`) documented in
  PROJECT_STATE.md, rather than needing a live LLM call.
"""

import os

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://twinops:twinops_dev_password@localhost:5432/twinops_test",
)
os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ.setdefault("JWT_SECRET_KEY", "test-only-secret-do-not-use-in-production")
os.environ.setdefault("GROQ_API_KEY", "")
os.environ.setdefault("ENVIRONMENT", "test")

import uuid  # noqa: E402
from collections.abc import AsyncGenerator  # noqa: E402

import pytest  # noqa: E402
import pytest_asyncio  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker  # noqa: E402

import app.models  # noqa: E402,F401  registers every model on Base.metadata
from app.core.config import get_settings  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import engine as app_engine  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import app  # noqa: E402

get_settings.cache_clear()


@pytest_asyncio.fixture(scope="session", autouse=True)
async def _create_schema():
    """Creates every table once for the test session, drops them afterward.

    Uses `Base.metadata` (not `infra/schema.sql`) so this suite tracks the
    SQLAlchemy models directly — the same source of truth the app itself
    runs against.
    """
    async with app_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with app_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await app_engine.dispose()


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with app_engine.connect() as conn:
        outer_txn = await conn.begin()
        session_factory = async_sessionmaker(
            bind=conn,
            expire_on_commit=False,
            autoflush=False,
            join_transaction_mode="create_savepoint",
        )
        async with session_factory() as session:
            yield session
        await outer_txn.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def make_user(client: AsyncClient):
    """Factory fixture: `await make_user(role="admin")` registers a fresh
    user with a unique email and returns `(user_json, auth_headers)`.
    Registration has no role restriction in this API by design (any caller
    can self-register as any valid role) — this fixture uses that as-is
    rather than working around it.
    """

    async def _make(role: str = "analyst") -> tuple[dict, dict]:
        email = f"{role}-{uuid.uuid4().hex[:10]}@example.com"
        password = "correct-horse-battery-staple"
        register_resp = await client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "password": password,
                "full_name": f"Test {role.title()}",
                "role": role,
            },
        )
        assert register_resp.status_code == 201, register_resp.text
        user = register_resp.json()

        login_resp = await client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": password},
        )
        assert login_resp.status_code == 200, login_resp.text
        token = login_resp.json()["access_token"]
        return user, {"Authorization": f"Bearer {token}"}

    return _make


@pytest_asyncio.fixture
async def admin_headers(make_user) -> dict:
    _, headers = await make_user(role="admin")
    return headers


@pytest_asyncio.fixture
async def analyst_headers(make_user) -> dict:
    _, headers = await make_user(role="analyst")
    return headers


@pytest_asyncio.fixture
async def viewer_headers(make_user) -> dict:
    _, headers = await make_user(role="viewer")
    return headers
