
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from typing import Literal

import jwt
from pwdlib import PasswordHash
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import get_db
from app.models import User
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
eval_router = APIRouter(prefix="/api", tags=["Evaluation"])

password_hash = PasswordHash.recommended()
security = HTTPBearer()

SECRET_KEY = "twiggy-genie-development-secret-change-before-deployment"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60


# Evaluation request schemas
class EvalProfile(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: int = Field(default=500, ge=1, le=100000)


class EvalTokenRequest(BaseModel):
    profile: EvalProfile


# JWT token creation
def create_access_token(user_id: str):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": user_id,
        "exp": expire
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# Authentication dependency
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user


# Register
@router.post("/register", response_model=TokenResponse)
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.email == data.email.lower()
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    if data.diet not in ["veg", "jain", "eggetarian", "nonveg"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid diet preference"
        )

    if data.budget < 1:
        raise HTTPException(
            status_code=400,
            detail="Budget must be greater than zero"
        )

    user = User(
        name=data.name,
        email=data.email.lower(),
        hashed_password=password_hash.hash(data.password),
        city=data.city,
        address=data.address,
        diet=data.diet,
        allergens=data.allergens,
        budget=data.budget
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "user": user
    }


# Login
@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == data.email.lower()
    ).first()

    if not user or not password_hash.verify(
        data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "user": user
    }


# Current user profile
@router.get("/me", response_model=UserResponse)
def get_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


# Evaluation token endpoint
@eval_router.post("/eval/token")
def create_eval_token(
    data: EvalTokenRequest,
    db: Session = Depends(get_db)
):
    unique_id = str(uuid4())

    user = User(
        name="Evaluation User",
        email=f"eval_{unique_id}@twiggy.local",
        hashed_password=password_hash.hash(str(uuid4())),
        city=data.profile.city,
        address="",
        diet=data.profile.diet,
        allergens=data.profile.allergens,
        budget=data.profile.budget
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id)

    return {"token": token}
