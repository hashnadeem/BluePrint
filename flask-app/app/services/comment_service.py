from app.database.db import db
from app.models import Comment, Task, User
from app.utils.errors import NotFoundError


def create_comment(task_id, data):
    if not Task.query.get(task_id):
        raise NotFoundError(f"Task {task_id} not found")
    if not User.query.get(data["author_id"]):
        raise NotFoundError(f"Author user {data['author_id']} not found")

    comment = Comment(task_id=task_id, author_id=data["author_id"], body=data["body"])
    db.session.add(comment)
    db.session.commit()
    return comment


def list_comments_for_task(task_id):
    if not Task.query.get(task_id):
        raise NotFoundError(f"Task {task_id} not found")
    return Comment.query.filter_by(task_id=task_id).order_by(Comment.id).all()


def delete_comment(comment_id):
    comment = Comment.query.get(comment_id)
    if not comment:
        raise NotFoundError(f"Comment {comment_id} not found")
    db.session.delete(comment)
    db.session.commit()
