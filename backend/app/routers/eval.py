from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.routers.auth import create_access_token, password_hash


router = APIRouter(prefix="/api/eval", tags=["Evaluation"])


class EvalTokenRequest(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str = Field(min_length=1, max_length=100)
    budget: int = Field(default=500, ge=1, le=100000)


@router.post("/token")
def create_eval_token(
    data: EvalTokenRequest,
    db: Session = Depends(get_db)
):
    email = f"eval-{uuid4().hex}@twiggy.local"

    user = User(
        name="Evaluation User",
        email=email,
        hashed_password=password_hash.hash(uuid4().hex),
        address="Evaluation Address",
        city=data.city,
        diet=data.diet,
        allergens=data.allergens,
        budget=data.budget
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token(user.id)

        return {"token": token}

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create evaluation token"
        )