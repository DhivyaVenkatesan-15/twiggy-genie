
from datetime import datetime
from pydantic import BaseModel, Field


class PreviewOrderResponse(BaseModel):
    order_id: str
    confirmation_id: str
    expires_at: datetime
    restaurant_id: str
    items: list[dict]
    total_amount: int
    delivery_address: str
    message: str


class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    confirm_high_value: bool = False


class OrderResponse(BaseModel):
    order_id: str
    restaurant_id: str
    status: str
    items: list[dict]
    total_amount: int
    delivery_address: str
    message: str


class CancelOrderResponse(BaseModel):
    order_id: str
    status: str
    message: str
