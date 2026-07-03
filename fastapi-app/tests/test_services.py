import pytest
from app.services import user_service, project_service, task_service
from app.schemas import UserCreate, ProjectCreate, TaskCreate
from app.utils.errors import NotFoundError, ConflictError


def test_user_service_create_and_get(db_session):
    user = user_service.create_user(db_session, UserCreate(name="Bob", email="bob@x.com", password="password123"))
    assert user.id is not None

    fetched = user_service.get_user(db_session, user.id)
    assert fetched.email == "bob@x.com"


def test_user_service_duplicate_email_raises(db_session):
    user_service.create_user(db_session, UserCreate(name="Bob", email="dup@x.com", password="password123"))
    with pytest.raises(ConflictError):
        user_service.create_user(db_session, UserCreate(name="Bob2", email="dup@x.com", password="password123"))


def test_user_service_not_found_raises(db_session):
    with pytest.raises(NotFoundError):
        user_service.get_user(db_session, 9999)


def test_project_service_requires_valid_owner(db_session):
    with pytest.raises(NotFoundError):
        project_service.create_project(db_session, ProjectCreate(name="P", owner_id=9999))


def test_task_service_filters_by_status(db_session):
    user = user_service.create_user(db_session, UserCreate(name="U", email="u@x.com", password="password123"))
    project = project_service.create_project(db_session, ProjectCreate(name="P", owner_id=user.id))

    task_service.create_task(db_session, TaskCreate(title="A", project_id=project.id, status="todo"))
    task_service.create_task(db_session, TaskCreate(title="B", project_id=project.id, status="done"))

    query = task_service.list_tasks_query(db_session, project_id=project.id, status="done")
    results = query.all()
    assert len(results) == 1
    assert results[0].title == "B"


def test_task_service_tag_resolution_reuses_existing_tag(db_session):
    user = user_service.create_user(db_session, UserCreate(name="U", email="u2@x.com", password="password123"))
    project = project_service.create_project(db_session, ProjectCreate(name="P", owner_id=user.id))

    t1 = task_service.create_task(db_session, TaskCreate(title="A", project_id=project.id, tags=["backend"]))
    t2 = task_service.create_task(db_session, TaskCreate(title="B", project_id=project.id, tags=["backend"]))

    assert t1.tags[0].id == t2.tags[0].id
