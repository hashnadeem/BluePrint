from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.dependencies import get_db, get_current_user
from app.schemas import LoginRequest, UserOut
from app.models import User
from app.utils.response import success_response
from app.utils.auth import create_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_token(user)
    return success_response(
        {"token": token, "user": UserOut.model_validate(user)}, "Login successful"
    )


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return success_response(UserOut.model_validate(user), "Current user")
