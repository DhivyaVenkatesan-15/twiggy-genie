
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.routers.auth import get_current_user

from app.schemas.profile import (
    ProfileUpdateRequest,
    ProfileResponse
)

router = APIRouter(
    prefix="/api/profile",
    tags=["User Profile"]
)


@router.get("/", response_model=ProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


@router.put("/", response_model=ProfileResponse)
def update_profile(
    data: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No profile details provided."
        )

    for field, value in updates.items():

        if field != "address" and value is None:
            raise HTTPException(
                status_code=400,
                detail=f"{field} cannot be empty."
            )

        if isinstance(value, str):
            value = value.strip()

            if field != "address" and not value:
                raise HTTPException(
                    status_code=400,
                    detail=f"{field} cannot be empty."
                )

        if field == "allergens":
            value = list({
                item.strip().lower()
                for item in value
                if item and item.strip()
            })

        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return current_user
