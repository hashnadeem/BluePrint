"""
Authentication layer.

Uses itsdangerous (already bundled with Flask) as a lightweight signed-token
mechanism — functionally similar to a JWT: the token encodes {user_id, role},
is signed with SECRET_KEY, and expires after 24 hours. A real production system
would likely use a proper JWT library or session cookies; this keeps the
assessment dependency-free while still being a genuine, verifiable auth flow.
"""
from functools import wraps
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from flask import current_app, request
from app.models import User
from app.utils.errors import AppError

TOKEN_MAX_AGE_SECONDS = 60 * 60 * 24  # 24 hours


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="auth-token")


def create_token(user):
    return _serializer().dumps({"user_id": user.id, "role": user.role})


def decode_token(token):
    try:
        return _serializer().loads(token, max_age=TOKEN_MAX_AGE_SECONDS)
    except (BadSignature, SignatureExpired):
        return None


def get_token_from_header():
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header[7:]
    return None


def get_authenticated_user():
    token = get_token_from_header()
    data = decode_token(token) if token else None
    if not data:
        return None
    return User.query.get(data["user_id"])


def require_auth(role=None):
    """Route decorator. Raises 401 if not authenticated, 403 if role doesn't match."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            user = get_authenticated_user()
            if not user:
                raise AppError("Authentication required", 401)
            if role and user.role != role:
                raise AppError(f"'{role}' access required", 403)
            request.current_user = user
            return f(*args, **kwargs)
        return wrapper
    return decorator
