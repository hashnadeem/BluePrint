from werkzeug.security import generate_password_hash
from app.database.db import db
from app.models import User
from app.utils.errors import NotFoundError, ConflictError


def create_user(data):
    if User.query.filter_by(email=data["email"]).first():
        raise ConflictError("A user with this email already exists")

    user = User(
        name=data["name"],
        email=data["email"],
        password_hash=generate_password_hash(data["password"]),
        role=data.get("role", "member"),
    )
    db.session.add(user)
    db.session.commit()
    return user


def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        raise NotFoundError(f"User {user_id} not found")
    return user


def list_users():
    return User.query.order_by(User.id).all()


def delete_user(user_id):
    user = get_user(user_id)
    db.session.delete(user)
    db.session.commit()
