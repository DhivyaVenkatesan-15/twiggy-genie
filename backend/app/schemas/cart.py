from pydantic import BaseModel, Field
from typing import List


class AddCartItemRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)


class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(ge=1, le=20)


class CartItemResponse(BaseModel):
    id: str
    dish_id: str
    dish_name: str
    restaurant_id: str
    quantity: int
    unit_price: int
    subtotal: int
    allergens: List[str]


class CartResponse(BaseModel):
    cart_id: str
    restaurant_id: str | None
    items: List[CartItemResponse]
    total_amount: int
    item_count: int