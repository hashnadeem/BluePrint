def _create_user(client, email="alice@example.com"):
    return client.post("/api/users", json={"name": "Alice", "email": email, "password": "password123"})


def test_health_check(client):
    r = client.get("/health")
    assert r.status_code == 200


def test_create_user_success(client):
    r = _create_user(client)
    assert r.status_code == 201
    body = r.get_json()
    assert body["success"] is True
    assert body["data"]["email"] == "alice@example.com"


def test_create_user_validation_error(client):
    r = client.post("/api/users", json={"name": ""})
    assert r.status_code == 422
    body = r.get_json()
    assert body["success"] is False
    assert "email" in body["errors"]
    assert "password" in body["errors"]


def test_create_user_duplicate_email_conflict(client):
    _create_user(client)
    r = _create_user(client)  # same email again
    assert r.status_code == 409


def test_get_user_not_found(client):
    r = client.get("/api/users/9999")
    assert r.status_code == 404
    assert r.get_json()["success"] is False


def test_create_project_and_task_flow(client):
    user_id = _create_user(client).get_json()["data"]["id"]

    r = client.post("/api/projects", json={"name": "Test Project", "owner_id": user_id})
    assert r.status_code == 201
    project_id = r.get_json()["data"]["id"]

    r = client.post("/api/tasks", json={
        "title": "Do the thing", "project_id": project_id,
        "assignee_id": user_id, "priority": "high", "tags": ["urgent"],
    })
    assert r.status_code == 201
    task = r.get_json()["data"]
    assert task["priority"] == "high"
    assert "urgent" in task["tags"]


def test_task_filter_search_pagination(client):
    user_id = _create_user(client).get_json()["data"]["id"]
    project_id = client.post("/api/projects", json={"name": "P", "owner_id": user_id}).get_json()["data"]["id"]

    for i in range(15):
        client.post("/api/tasks", json={"title": f"Task {i}", "project_id": project_id, "priority": "low"})
    client.post("/api/tasks", json={"title": "Fix login bug", "project_id": project_id, "priority": "high"})

    r = client.get(f"/api/tasks?project_id={project_id}&priority=high&search=login&page=1&page_size=5")
    body = r.get_json()
    assert r.status_code == 200
    assert body["meta"]["total_items"] == 1
    assert body["data"][0]["title"] == "Fix login bug"


def test_report_generation_endpoint(client):
    user_id = _create_user(client).get_json()["data"]["id"]
    project_id = client.post("/api/projects", json={"name": "P", "owner_id": user_id}).get_json()["data"]["id"]
    client.post("/api/tasks", json={"title": "T1", "project_id": project_id, "status": "done"})
    client.post("/api/tasks", json={"title": "T2", "project_id": project_id, "status": "todo"})

    r = client.get(f"/api/projects/{project_id}/report")
    assert r.status_code == 200
    data = r.get_json()["data"]
    assert data["total_tasks"] == 2
    assert data["tasks_by_status"]["done"] == 1
    assert "generation_time_seconds" in data


def test_delete_task_returns_success(client):
    user_id = _create_user(client).get_json()["data"]["id"]
    project_id = client.post("/api/projects", json={"name": "P", "owner_id": user_id}).get_json()["data"]["id"]
    task_id = client.post("/api/tasks", json={"title": "T", "project_id": project_id}).get_json()["data"]["id"]

    r = client.delete(f"/api/tasks/{task_id}")
    assert r.status_code == 200

    r = client.get(f"/api/tasks/{task_id}")
    assert r.status_code == 404
