import pytest
from sqlalchemy.exc import IntegrityError
from app.models import User, Project, Task, Comment, Tag


def test_user_email_unique_constraint(app, db):
    u1 = User(name="A", email="dup@x.com", password_hash="x")
    db.session.add(u1)
    db.session.commit()

    u2 = User(name="B", email="dup@x.com", password_hash="x")
    db.session.add(u2)
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_project_deletion_cascades_to_tasks(app, db):
    user = User(name="A", email="a@x.com", password_hash="x")
    db.session.add(user)
    db.session.commit()

    project = Project(name="P", owner_id=user.id)
    db.session.add(project)
    db.session.commit()

    task = Task(title="T", project_id=project.id)
    db.session.add(task)
    db.session.commit()
    task_id = task.id

    db.session.delete(project)
    db.session.commit()

    assert db.session.get(Task, task_id) is None


def test_task_deletion_cascades_to_comments(app, db):
    user = User(name="A", email="b@x.com", password_hash="x")
    db.session.add(user)
    db.session.commit()

    project = Project(name="P", owner_id=user.id)
    db.session.add(project)
    db.session.commit()

    task = Task(title="T", project_id=project.id)
    db.session.add(task)
    db.session.commit()

    comment = Comment(task_id=task.id, author_id=user.id, body="hi")
    db.session.add(comment)
    db.session.commit()
    comment_id = comment.id

    db.session.delete(task)
    db.session.commit()

    assert db.session.get(Comment, comment_id) is None


def test_task_tag_many_to_many_relationship(app, db):
    user = User(name="A", email="c@x.com", password_hash="x")
    db.session.add(user)
    db.session.commit()
    project = Project(name="P", owner_id=user.id)
    db.session.add(project)
    db.session.commit()

    tag1 = Tag(name="frontend")
    tag2 = Tag(name="urgent")
    task = Task(title="T", project_id=project.id, tags=[tag1, tag2])
    db.session.add(task)
    db.session.commit()

    assert len(task.tags) == 2
    assert tag1.tasks[0].id == task.id
