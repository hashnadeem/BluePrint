from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.schemas import CommentCreate, CommentOut
from app.services import comment_service
from app.utils.response import success_response

router = APIRouter(tags=["comments"])


@router.post("/api/tasks/{task_id}/comments")
def create_comment(task_id: int, payload: CommentCreate, db: Session = Depends(get_db)):
    comment = comment_service.create_comment(db, task_id, payload)
    return success_response(CommentOut.model_validate(comment), "Comment created", 201)


@router.get("/api/tasks/{task_id}/comments")
def list_comments(task_id: int, db: Session = Depends(get_db)):
    comments = comment_service.list_comments_for_task(db, task_id)
    return success_response([CommentOut.model_validate(c) for c in comments], "Comments retrieved")


@router.delete("/api/comments/{comment_id}")
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    comment_service.delete_comment(db, comment_id)
    return success_response(None, "Comment deleted")
