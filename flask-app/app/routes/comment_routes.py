from flask import Blueprint, request
from marshmallow import ValidationError as MarshmallowValidationError
from app.services import comment_service
from app.validation import CommentCreateSchema
from app.utils.response import success_response
from app.utils.errors import ValidationError

bp = Blueprint("comments", __name__, url_prefix="/api/tasks/<int:task_id>/comments")
bp_root = Blueprint("comments_root", __name__, url_prefix="/api/comments")


@bp.post("")
def create_comment(task_id):
    try:
        data = CommentCreateSchema().load(request.get_json(force=True, silent=True) or {})
    except MarshmallowValidationError as e:
        raise ValidationError("Invalid comment data", errors=e.messages)

    comment = comment_service.create_comment(task_id, data)
    return success_response(comment.to_dict(), "Comment created", 201)


@bp.get("")
def list_comments(task_id):
    comments = comment_service.list_comments_for_task(task_id)
    return success_response([c.to_dict() for c in comments], "Comments retrieved")


@bp_root.delete("/<int:comment_id>")
def delete_comment(comment_id):
    comment_service.delete_comment(comment_id)
    return success_response(None, "Comment deleted")
