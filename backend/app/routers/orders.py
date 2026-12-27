
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.routers.auth import get_current_user

from app.schemas.order import (
    PreviewOrderResponse,
    PlaceOrderRequest,
    OrderResponse,
    CancelOrderResponse
)

from app.services.order_service import (
    preview_order,
    place_order,
    track_order,
    cancel_order
)


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


@router.post(
    "/preview",
    response_model=PreviewOrderResponse
)
def preview_order_api(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return preview_order(db, current_user)


@router.post(
    "/place",
    response_model=OrderResponse
)
def place_order_api(
    data: PlaceOrderRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return place_order(
        db,
        current_user,
        data.confirmation_id,
        data.confirm_high_value
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse
)
def track_order_api(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return track_order(
        db,
        current_user,
        order_id
    )


@router.post(
    "/{order_id}/cancel",
    response_model=CancelOrderResponse
)
def cancel_order_api(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return cancel_order(
        db,
        current_user,
        order_id
    )
