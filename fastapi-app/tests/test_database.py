import pytest
from sqlalchemy.exc import IntegrityError
from app.models import User, Project, Task, Comment, Tag


def test_user_email_unique_constraint(db_session):
    u1 = User(name="A", email="dup@x.com", password_hash="x")
    db_session.add(u1)
    db_session.commit()

    u2 = User(name="B", email="dup@x.com", password_hash="x")
    db_session.add(u2)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_project_deletion_cascades_to_tasks(db_session):
    user = User(name="A", email="a@x.com", password_hash="x")
    db_session.add(user)
    db_session.commit()

    project = Project(name="P", owner_id=user.id)
    db_session.add(project)
    db_session.commit()

    task = Task(title="T", project_id=project.id)
    db_session.add(task)
    db_session.commit()
    task_id = task.id

    db_session.delete(project)
    db_session.commit()

    assert db_session.get(Task, task_id) is None


def test_task_deletion_cascades_to_comments(db_session):
    user = User(name="A", email="b@x.com", password_hash="x")
    db_session.add(user)
    db_session.commit()
    project = Project(name="P", owner_id=user.id)
    db_session.add(project)
    db_session.commit()
    task = Task(title="T", project_id=project.id)
    db_session.add(task)
    db_session.commit()

    comment = Comment(task_id=task.id, author_id=user.id, body="hi")
    db_session.add(comment)
    db_session.commit()
    comment_id = comment.id

    db_session.delete(task)
    db_session.commit()

    assert db_session.get(Comment, comment_id) is None


def test_task_tag_many_to_many_relationship(db_session):
    user = User(name="A", email="c@x.com", password_hash="x")
    db_session.add(user)
    db_session.commit()
    project = Project(name="P", owner_id=user.id)
    db_session.add(project)
    db_session.commit()

    tag1 = Tag(name="frontend")
    tag2 = Tag(name="urgent")
    task = Task(title="T", project_id=project.id, tags=[tag1, tag2])
    db_session.add(task)
    db_session.commit()

    assert len(task.tags) == 2
    assert tag1.tasks[0].id == task.id
