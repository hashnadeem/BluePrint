import pytest
from app.services import user_service, project_service, task_service
from app.utils.errors import NotFoundError, ConflictError


def test_user_service_create_and_get(app, db):
    user = user_service.create_user({"name": "Bob", "email": "bob@x.com", "password": "password123"})
    assert user.id is not None

    fetched = user_service.get_user(user.id)
    assert fetched.email == "bob@x.com"


def test_user_service_duplicate_email_raises(app, db):
    user_service.create_user({"name": "Bob", "email": "dup@x.com", "password": "password123"})
    with pytest.raises(ConflictError):
        user_service.create_user({"name": "Bob2", "email": "dup@x.com", "password": "password123"})


def test_user_service_not_found_raises(app, db):
    with pytest.raises(NotFoundError):
        user_service.get_user(9999)


def test_project_service_requires_valid_owner(app, db):
    with pytest.raises(NotFoundError):
        project_service.create_project({"name": "P", "owner_id": 9999})


def test_task_service_filters_by_status(app, db):
    user = user_service.create_user({"name": "U", "email": "u@x.com", "password": "password123"})
    project = project_service.create_project({"name": "P", "owner_id": user.id})

    task_service.create_task({"title": "A", "project_id": project.id, "status": "todo"})
    task_service.create_task({"title": "B", "project_id": project.id, "status": "done"})

    query = task_service.list_tasks_query({"project_id": project.id, "status": "done"})
    results = query.all()
    assert len(results) == 1
    assert results[0].title == "B"


def test_task_service_tag_resolution_reuses_existing_tag(app, db):
    user = user_service.create_user({"name": "U", "email": "u2@x.com", "password": "password123"})
    project = project_service.create_project({"name": "P", "owner_id": user.id})

    t1 = task_service.create_task({"title": "A", "project_id": project.id, "tags": ["backend"]})
    t2 = task_service.create_task({"title": "B", "project_id": project.id, "tags": ["backend"]})

    # Same tag name should resolve to the same Tag row, not create duplicates
    assert t1.tags[0].id == t2.tags[0].id
