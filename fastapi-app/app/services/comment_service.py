from sqlalchemy.orm import Session
from app.models import Comment, Task, User
from app.utils.errors import NotFoundError


def create_comment(db: Session, task_id: int, data) -> Comment:
    if not db.query(Task).get(task_id):
        raise NotFoundError(f"Task {task_id} not found")
    if not db.query(User).get(data.author_id):
        raise NotFoundError(f"Author user {data.author_id} not found")

    comment = Comment(task_id=task_id, author_id=data.author_id, body=data.body)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def list_comments_for_task(db: Session, task_id: int):
    if not db.query(Task).get(task_id):
        raise NotFoundError(f"Task {task_id} not found")
    return db.query(Comment).filter_by(task_id=task_id).order_by(Comment.id).all()


def delete_comment(db: Session, comment_id: int):
    comment = db.query(Comment).get(comment_id)
    if not comment:
        raise NotFoundError(f"Comment {comment_id} not found")
    db.delete(comment)
    db.commit()
