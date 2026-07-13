"""
Covers the hand-written (non-generic-CRUD) scenario/simulation routers and
the Milestone 3 AI pipeline's entry point. `GROQ_API_KEY` is left unset for
the whole suite (see conftest.py), so `run_simulation_endpoint` tests exercise
the real, designed-for graceful-failure path documented in PROJECT_STATE.md:
a simulation that can't reach an LLM ends up `status: "failed"` with a clear
reason, returned as a normal 200 — not a 500.
"""

import pytest

pytestmark = pytest.mark.asyncio


async def test_create_scenario(client, analyst_headers):
    resp = await client.post(
        "/api/v1/scenarios",
        json={
            "name": "Key supplier delayed two weeks",
            "scenario_type": "supplier_delay",
            "input_parameters": {"supplier_name": "Acme Corp", "delay_days": 14},
        },
        headers=analyst_headers,
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["scenario_type"] == "supplier_delay"
    assert body["input_parameters"]["delay_days"] == 14


async def test_create_scenario_invalid_type_is_409(client, analyst_headers):
    resp = await client.post(
        "/api/v1/scenarios",
        json={"name": "Bogus scenario", "scenario_type": "not_a_real_type", "input_parameters": {}},
        headers=analyst_headers,
    )
    assert resp.status_code == 409


async def test_viewer_cannot_create_scenario(client, viewer_headers):
    resp = await client.post(
        "/api/v1/scenarios",
        json={"name": "Viewer scenario", "scenario_type": "supplier_delay", "input_parameters": {}},
        headers=viewer_headers,
    )
    assert resp.status_code == 403


async def _create_scenario(client, headers, scenario_type="budget_change"):
    resp = await client.post(
        "/api/v1/scenarios",
        json={"name": "Test scenario", "scenario_type": scenario_type, "input_parameters": {}},
        headers=headers,
    )
    assert resp.status_code == 201
    return resp.json()


async def test_create_simulation_for_scenario(client, analyst_headers):
    scenario = await _create_scenario(client, analyst_headers)

    resp = await client.post(
        "/api/v1/simulations",
        json={"scenario_id": scenario["id"]},
        headers=analyst_headers,
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["scenario_id"] == scenario["id"]
    assert body["status"] == "queued"


async def test_create_simulation_for_unknown_scenario_is_404(client, analyst_headers):
    resp = await client.post(
        "/api/v1/simulations",
        json={"scenario_id": "00000000-0000-0000-0000-000000000000"},
        headers=analyst_headers,
    )
    assert resp.status_code == 404


async def test_run_simulation_without_groq_key_fails_gracefully(client, analyst_headers):
    """The core Milestone 3 contract: no LLM access -> 200 + status='failed',
    never a 500, and the failure reason is legible."""
    scenario = await _create_scenario(client, analyst_headers)
    sim_resp = await client.post(
        "/api/v1/simulations", json={"scenario_id": scenario["id"]}, headers=analyst_headers
    )
    simulation_id = sim_resp.json()["id"]

    run_resp = await client.post(
        f"/api/v1/simulations/{simulation_id}/run", headers=analyst_headers
    )
    assert run_resp.status_code == 200
    body = run_resp.json()
    assert body["status"] == "failed"


async def test_rerunning_a_failed_simulation_is_allowed(client, analyst_headers):
    scenario = await _create_scenario(client, analyst_headers)
    sim_resp = await client.post(
        "/api/v1/simulations", json={"scenario_id": scenario["id"]}, headers=analyst_headers
    )
    simulation_id = sim_resp.json()["id"]

    first_run = await client.post(
        f"/api/v1/simulations/{simulation_id}/run", headers=analyst_headers
    )
    assert first_run.status_code == 200
    assert first_run.json()["status"] == "failed"

    second_run = await client.post(
        f"/api/v1/simulations/{simulation_id}/run", headers=analyst_headers
    )
    assert second_run.status_code == 200


async def test_agent_runs_are_persisted_even_on_failure(client, analyst_headers):
    """Per-step `AgentRun` persistence (not just at the end) is a specific
    Milestone 3 design point — verify the trace is inspectable after a
    failed run, not silently dropped."""
    scenario = await _create_scenario(client, analyst_headers)
    sim_resp = await client.post(
        "/api/v1/simulations", json={"scenario_id": scenario["id"]}, headers=analyst_headers
    )
    simulation_id = sim_resp.json()["id"]

    await client.post(f"/api/v1/simulations/{simulation_id}/run", headers=analyst_headers)

    runs_resp = await client.get(
        f"/api/v1/simulations/{simulation_id}/agent-runs", headers=analyst_headers
    )
    assert runs_resp.status_code == 200
    runs = runs_resp.json()
    assert len(runs) >= 1
    assert runs[0]["agent_name"] == "planner"
    assert runs[0]["sequence_order"] == 0


async def test_agent_runs_for_unknown_simulation_is_404(client, analyst_headers):
    resp = await client.get(
        "/api/v1/simulations/00000000-0000-0000-0000-000000000000/agent-runs",
        headers=analyst_headers,
    )
    assert resp.status_code == 404


async def test_run_guard_rejects_already_completed_simulation(client, analyst_headers, db_session):
    """The re-run guard (409 for anything other than 'queued'/'failed') can't
    be reached by actually completing a run in this suite (no Groq key), so
    this test drives the simulation into a 'completed' state directly at the
    DB layer -- same session the API is using in-process -- to verify the
    guard itself, independent of how a simulation got there."""
    import uuid as uuid_module

    from app.models.twin import Simulation

    scenario = await _create_scenario(client, analyst_headers)
    sim_resp = await client.post(
        "/api/v1/simulations", json={"scenario_id": scenario["id"]}, headers=analyst_headers
    )
    simulation_id = sim_resp.json()["id"]

    simulation = await db_session.get(Simulation, uuid_module.UUID(simulation_id))
    simulation.status = "completed"
    await db_session.flush()

    run_resp = await client.post(
        f"/api/v1/simulations/{simulation_id}/run", headers=analyst_headers
    )
    assert run_resp.status_code == 409
