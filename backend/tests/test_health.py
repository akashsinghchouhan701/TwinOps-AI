import pytest

pytestmark = pytest.mark.asyncio


async def test_health_endpoint(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"


async def test_root_endpoint(client):
    resp = await client.get("/")
    assert resp.status_code == 200
    assert resp.json()["service"] == "TwinOps AI API"


async def test_openapi_schema_generates(client):
    """Regression guard: this specifically exercises the generic `Page[T]`
    model across every CRUD resource, which is the part most likely to break
    silently (per Milestone 2's own verification notes)."""
    resp = await client.get("/openapi.json")
    assert resp.status_code == 200
    schema = resp.json()
    assert schema["info"]["title"] == "TwinOps AI API"
    assert len(schema["paths"]) > 0
