from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.routers.auth import get_current_user
from app.schemas.cart import (
    AddCartItemRequest,
    UpdateCartItemRequest,
    CartResponse
)
from app.services.cart_service import (
    get_cart_response,
    add_item_to_cart,
    update_cart_item,
    remove_cart_item
)

router = APIRouter(
    prefix="/api/cart",
    tags=["Shopping Cart"]
)


@router.get("/", response_model=CartResponse)
def view_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_cart_response(db, current_user)


@router.post("/items", response_model=CartResponse)
def add_cart_item(
    data: AddCartItemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return add_item_to_cart(
        db, current_user, data.dish_id, data.quantity
    )


@router.patch("/items/{item_id}", response_model=CartResponse)
def change_cart_item_quantity(
    item_id: str,
    data: UpdateCartItemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return update_cart_item(
        db, current_user, item_id, data.quantity
    )


@router.delete("/items/{item_id}", response_model=CartResponse)
def delete_cart_item(
    item_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return remove_cart_item(db, current_user, item_id)