import pytest

pytestmark = pytest.mark.asyncio


async def test_negative_headcount_target_is_422(client, admin_headers):
    resp = await client.post(
        "/api/v1/departments",
        json={"name": "Invalid Dept", "headcount_target": -5},
        headers=admin_headers,
    )
    assert resp.status_code == 422


async def test_supplier_reliability_score_out_of_range_is_422(client, admin_headers):
    resp = await client.post(
        "/api/v1/suppliers",
        json={"name": "Bad Supplier", "reliability_score": 150, "avg_lead_time_days": 5},
        headers=admin_headers,
    )
    assert resp.status_code == 422


async def test_supplier_within_range_succeeds(client, admin_headers):
    resp = await client.post(
        "/api/v1/suppliers",
        json={"name": "Good Supplier", "reliability_score": 87.5, "avg_lead_time_days": 5},
        headers=admin_headers,
    )
    assert resp.status_code == 201
    assert float(resp.json()["reliability_score"]) == 87.5


async def test_inventory_item_requires_valid_supplier(client, admin_headers):
    resp = await client.post(
        "/api/v1/inventory",
        json={
            "supplier_id": "00000000-0000-0000-0000-000000000000",
            "sku": "SKU-001",
            "name": "Widget",
            "quantity_on_hand": 10,
            "reorder_point": 2,
            "unit_cost": 4.5,
        },
        headers=admin_headers,
    )
    # No supplier with that id exists -> FK violation -> the generic
    # IntegrityError handler maps it to 409, not a 500.
    assert resp.status_code == 409


async def test_missing_required_field_is_422(client, admin_headers):
    resp = await client.post(
        "/api/v1/departments",
        json={"headcount_target": 5},  # missing required "name"
        headers=admin_headers,
    )
    assert resp.status_code == 422
    errors = resp.json()["error"]["details"]["errors"]
    assert any(err["loc"][-1] == "name" for err in errors)
