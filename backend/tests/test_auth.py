import pytest

pytestmark = pytest.mark.asyncio


async def test_register_returns_201_and_never_leaks_password_hash(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "new.user@example.com",
            "password": "correct-horse-battery-staple",
            "full_name": "New User",
            "role": "analyst",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "new.user@example.com"
    assert "password" not in body
    assert "hashed_password" not in body


async def test_register_duplicate_email_is_409(client):
    payload = {
        "email": "dup@example.com",
        "password": "correct-horse-battery-staple",
        "full_name": "Dup User",
        "role": "analyst",
    }
    first = await client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201

    second = await client.post("/api/v1/auth/register", json=payload)
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "conflict"


async def test_register_weak_password_is_422(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "weak@example.com",
            "password": "short",
            "full_name": "Weak Password",
            "role": "analyst",
        },
    )
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "validation_error"


async def test_register_invalid_role_is_409(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "badrole@example.com",
            "password": "correct-horse-battery-staple",
            "full_name": "Bad Role",
            "role": "superuser",
        },
    )
    assert resp.status_code == 409


async def test_login_success_returns_bearer_token(client):
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "login.ok@example.com",
            "password": "correct-horse-battery-staple",
            "full_name": "Login Ok",
            "role": "analyst",
        },
    )
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "login.ok@example.com", "password": "correct-horse-battery-staple"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and len(body["access_token"]) > 0


async def test_login_wrong_password_is_401(client):
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "login.bad@example.com",
            "password": "correct-horse-battery-staple",
            "full_name": "Login Bad",
            "role": "analyst",
        },
    )
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "login.bad@example.com", "password": "wrong-password"},
    )
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "unauthorized"


async def test_login_unknown_email_is_401(client):
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "nobody@example.com", "password": "whatever12345"},
    )
    assert resp.status_code == 401


async def test_me_requires_authentication(client):
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


async def test_me_rejects_malformed_token(client):
    resp = await client.get(
        "/api/v1/auth/me", headers={"Authorization": "Bearer not-a-real-jwt"}
    )
    assert resp.status_code == 401


async def test_me_returns_current_user_profile(client, analyst_headers):
    resp = await client.get("/api/v1/auth/me", headers=analyst_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["role"] == "analyst"
    assert body["is_active"] is True
