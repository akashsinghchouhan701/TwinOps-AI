"""
Exercises the generic `CRUDService` / `build_crud_router()` factory that
powers 11 of the 13 resource routers. Departments and Employees stand in for
the whole family here (they share the same generic code path), rather than
re-testing the same factory logic once per resource.
"""

import pytest

pytestmark = pytest.mark.asyncio


# --- Basic CRUD lifecycle -----------------------------------------------


async def test_create_list_get_department(client, admin_headers):
    create_resp = await client.post(
        "/api/v1/departments",
        json={"name": "Engineering", "headcount_target": 25},
        headers=admin_headers,
    )
    assert create_resp.status_code == 201
    dept = create_resp.json()
    assert dept["name"] == "Engineering"
    assert dept["headcount_target"] == 25

    list_resp = await client.get("/api/v1/departments", headers=admin_headers)
    assert list_resp.status_code == 200
    page = list_resp.json()
    assert page["total"] >= 1
    assert any(d["id"] == dept["id"] for d in page["items"])

    get_resp = await client.get(f"/api/v1/departments/{dept['id']}", headers=admin_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Engineering"


async def test_get_nonexistent_department_is_404(client, admin_headers):
    resp = await client.get(
        "/api/v1/departments/00000000-0000-0000-0000-000000000000",
        headers=admin_headers,
    )
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "not_found"


async def test_duplicate_department_name_is_409(client, admin_headers):
    payload = {"name": "Marketing", "headcount_target": 10}
    first = await client.post("/api/v1/departments", json=payload, headers=admin_headers)
    assert first.status_code == 201

    second = await client.post("/api/v1/departments", json=payload, headers=admin_headers)
    assert second.status_code == 409


async def test_patch_updates_only_the_provided_field(client, admin_headers):
    create_resp = await client.post(
        "/api/v1/departments",
        json={"name": "Sales", "headcount_target": 5},
        headers=admin_headers,
    )
    dept_id = create_resp.json()["id"]

    patch_resp = await client.patch(
        f"/api/v1/departments/{dept_id}",
        json={"headcount_target": 8},
        headers=admin_headers,
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["headcount_target"] == 8
    assert updated["name"] == "Sales"  # untouched


async def test_delete_department(client, admin_headers):
    create_resp = await client.post(
        "/api/v1/departments",
        json={"name": "Temporary Dept", "headcount_target": 1},
        headers=admin_headers,
    )
    dept_id = create_resp.json()["id"]

    delete_resp = await client.delete(f"/api/v1/departments/{dept_id}", headers=admin_headers)
    assert delete_resp.status_code == 204

    get_resp = await client.get(f"/api/v1/departments/{dept_id}", headers=admin_headers)
    assert get_resp.status_code == 404


async def test_delete_restricted_by_dependent_employee_is_409(client, admin_headers):
    """FK `ON DELETE RESTRICT` from employees -> departments (master-data
    reference, per the architecture convention in PROJECT_STATE.md)."""
    dept_resp = await client.post(
        "/api/v1/departments",
        json={"name": "Has Employees", "headcount_target": 3},
        headers=admin_headers,
    )
    dept_id = dept_resp.json()["id"]

    emp_resp = await client.post(
        "/api/v1/employees",
        json={
            "department_id": dept_id,
            "full_name": "Ada Lovelace",
            "title": "Engineer",
            "hired_at": "2024-01-15",
        },
        headers=admin_headers,
    )
    assert emp_resp.status_code == 201

    delete_resp = await client.delete(f"/api/v1/departments/{dept_id}", headers=admin_headers)
    assert delete_resp.status_code == 409


async def test_pagination_limit_and_offset(client, admin_headers):
    for i in range(3):
        resp = await client.post(
            "/api/v1/departments",
            json={"name": f"Paginated Dept {i}", "headcount_target": 1},
            headers=admin_headers,
        )
        assert resp.status_code == 201

    page1 = await client.get("/api/v1/departments?limit=1&offset=0", headers=admin_headers)
    page2 = await client.get("/api/v1/departments?limit=1&offset=1", headers=admin_headers)
    assert page1.status_code == 200 and page2.status_code == 200
    assert len(page1.json()["items"]) == 1
    assert len(page2.json()["items"]) == 1
    assert page1.json()["items"][0]["id"] != page2.json()["items"][0]["id"]


# --- Regression: explicit-null PATCH must clear the field ---------------


async def test_patch_explicit_null_clears_nullable_field(client, admin_headers):
    """Regression test for the Milestone 2 review-pass bug: `CRUDService.update()`
    used to silently drop any field a client explicitly set to `null`, because
    it re-filtered `is not None` on a dict `build_crud_router` had already
    pre-filtered with `exclude_unset=True`. Verifies the fix: `PATCH
    {"department_id": null}` on an employee actually unassigns the department,
    while a separate, later PATCH of an unrelated field still leaves
    `department_id` alone (partial-update semantics aren't broken by the fix).
    """
    dept_resp = await client.post(
        "/api/v1/departments",
        json={"name": "Null Patch Dept", "headcount_target": 2},
        headers=admin_headers,
    )
    dept_id = dept_resp.json()["id"]

    emp_resp = await client.post(
        "/api/v1/employees",
        json={
            "department_id": dept_id,
            "full_name": "Grace Hopper",
            "title": "Analyst",
            "hired_at": "2023-06-01",
        },
        headers=admin_headers,
    )
    employee = emp_resp.json()
    assert employee["department_id"] == dept_id

    clear_resp = await client.patch(
        f"/api/v1/employees/{employee['id']}",
        json={"department_id": None},
        headers=admin_headers,
    )
    assert clear_resp.status_code == 200
    assert clear_resp.json()["department_id"] is None

    unrelated_patch = await client.patch(
        f"/api/v1/employees/{employee['id']}",
        json={"title": "Senior Analyst"},
        headers=admin_headers,
    )
    assert unrelated_patch.status_code == 200
    body = unrelated_patch.json()
    assert body["title"] == "Senior Analyst"
    assert body["department_id"] is None  # still cleared, not resurrected


# --- RBAC ------------------------------------------------------------------


async def test_viewer_can_read_but_not_write(client, viewer_headers):
    list_resp = await client.get("/api/v1/departments", headers=viewer_headers)
    assert list_resp.status_code == 200

    create_resp = await client.post(
        "/api/v1/departments",
        json={"name": "Viewer Should Not Create", "headcount_target": 1},
        headers=viewer_headers,
    )
    assert create_resp.status_code == 403
    assert create_resp.json()["error"]["code"] == "forbidden"


async def test_analyst_can_write_but_not_delete(client, analyst_headers):
    create_resp = await client.post(
        "/api/v1/departments",
        json={"name": "Analyst Created", "headcount_target": 4},
        headers=analyst_headers,
    )
    assert create_resp.status_code == 201
    dept_id = create_resp.json()["id"]

    delete_resp = await client.delete(f"/api/v1/departments/{dept_id}", headers=analyst_headers)
    assert delete_resp.status_code == 403


async def test_unauthenticated_requests_are_401(client):
    resp = await client.get("/api/v1/departments")
    assert resp.status_code == 401
