from sqlalchemy.orm import Session
from app.models import User
from app.utils.errors import NotFoundError, ConflictError
from app.utils.auth import hash_password


def create_user(db: Session, data) -> User:
    if db.query(User).filter_by(email=data.email).first():
        raise ConflictError("A user with this email already exists")

    user = User(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=data.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user(db: Session, user_id: int) -> User:
    user = db.query(User).get(user_id)
    if not user:
        raise NotFoundError(f"User {user_id} not found")
    return user


def list_users(db: Session):
    return db.query(User).order_by(User.id).all()


def delete_user(db: Session, user_id: int):
    user = get_user(db, user_id)
    db.delete(user)
    db.commit()
