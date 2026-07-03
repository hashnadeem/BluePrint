from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.schemas import UserCreate, UserOut
from app.services import user_service
from app.utils.response import success_response

router = APIRouter(prefix="/api/users", tags=["users"])


@router.post("")
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    user = user_service.create_user(db, payload)
    return success_response(UserOut.model_validate(user), "User created", 201)


@router.get("")
def list_users(db: Session = Depends(get_db)):
    users = user_service.list_users(db)
    return success_response([UserOut.model_validate(u) for u in users], "Users retrieved")


@router.get("/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = user_service.get_user(db, user_id)
    return success_response(UserOut.model_validate(user), "User retrieved")


@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user_service.delete_user(db, user_id)
    return success_response(None, "User deleted")
