from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import current_user
from ..models import User
from ..schemas import LoginIn, TokenOut
from ..security import create_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

# Hash ficticio para que el login tarde lo mismo exista o no el usuario (evita enumeración).
_DUMMY_HASH = hash_password("dummy-password")


@router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == payload.username))
    ok = verify_password(payload.password, user.password_hash if user else _DUMMY_HASH)
    if not user or not ok:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuario o contraseña incorrectos")
    return TokenOut(
        access_token=create_token(user.id, user.role), username=user.username, role=user.role
    )


@router.get("/me", response_model=TokenOut)
def me(user: User = Depends(current_user)):
    return TokenOut(access_token="", username=user.username, role=user.role)
