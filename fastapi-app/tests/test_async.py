import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app

pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


async def test_async_task_create_and_list(async_client, setup_async_db):
    r = await async_client.post("/api/users", json={"name": "A", "email": "async1@x.com", "password": "password123"})
    user_id = r.json()["data"]["id"]

    r = await async_client.post("/api/projects", json={"name": "Async P", "owner_id": user_id})
    project_id = r.json()["data"]["id"]

    r = await async_client.post("/api/async/tasks", json={"title": "Async task", "project_id": project_id, "tags": ["x"]})
    assert r.status_code == 201
    assert r.json()["message"] == "Task created (async)"

    r = await async_client.get(f"/api/async/tasks?project_id={project_id}")
    assert r.status_code == 200
    assert r.json()["meta"]["total_items"] == 1


async def test_async_report_generation(async_client, setup_async_db):
    r = await async_client.post("/api/users", json={"name": "A", "email": "async2@x.com", "password": "password123"})
    user_id = r.json()["data"]["id"]
    r = await async_client.post("/api/projects", json={"name": "Async P2", "owner_id": user_id})
    project_id = r.json()["data"]["id"]
    await async_client.post("/api/async/tasks", json={"title": "T1", "project_id": project_id})

    r = await async_client.get(f"/api/async/projects/{project_id}/report")
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["total_tasks"] == 1
    assert "generation_time_seconds" in data
