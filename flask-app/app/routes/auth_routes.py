from flask import Blueprint, request
from marshmallow import Schema, fields, ValidationError as MarshmallowValidationError
from werkzeug.security import check_password_hash
from app.models import User
from app.utils.response import success_response
from app.utils.errors import ValidationError, AppError
from app.utils.auth import create_token, get_authenticated_user

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True)


@bp.post("/login")
def login():
    try:
        data = LoginSchema().load(request.get_json(force=True, silent=True) or {})
    except MarshmallowValidationError as e:
        raise ValidationError("Invalid login data", errors=e.messages)

    user = User.query.filter_by(email=data["email"]).first()
    if not user or not check_password_hash(user.password_hash, data["password"]):
        raise AppError("Invalid email or password", 401)

    token = create_token(user)
    return success_response({"token": token, "user": user.to_dict()}, "Login successful")


@bp.get("/me")
def me():
    user = get_authenticated_user()
    if not user:
        raise AppError("Authentication required", 401)
    return success_response(user.to_dict(), "Current user")
