from flask import Blueprint, request
from marshmallow import ValidationError as MarshmallowValidationError
from app.services import user_service
from app.validation import UserCreateSchema
from app.utils.response import success_response
from app.utils.errors import ValidationError
from app.utils.auth import require_auth

bp = Blueprint("users", __name__, url_prefix="/api/users")


@bp.post("")
def create_user():
    try:
        data = UserCreateSchema().load(request.get_json(force=True, silent=True) or {})
    except MarshmallowValidationError as e:
        raise ValidationError("Invalid user data", errors=e.messages)

    user = user_service.create_user(data)
    return success_response(user.to_dict(), "User created", 201)


@bp.get("")
def list_users():
    users = user_service.list_users()
    return success_response([u.to_dict() for u in users], "Users retrieved")


@bp.get("/<int:user_id>")
def get_user(user_id):
    user = user_service.get_user(user_id)
    return success_response(user.to_dict(), "User retrieved")


@bp.delete("/<int:user_id>")
@require_auth(role="admin")
def delete_user(user_id):
    user_service.delete_user(user_id)
    return success_response(None, "User deleted", 200)
