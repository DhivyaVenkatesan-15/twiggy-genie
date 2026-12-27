
from pydantic import BaseModel
from typing import Optional, List


class RestaurantResponse(BaseModel):
    id: str
    name: str
    city: str
    cuisine: Optional[str] = None
    description: Optional[str] = None
    rating: Optional[float] = None
    price_band: Optional[int] = None
    is_open: bool

    class Config:
        from_attributes = True


class DishResponse(BaseModel):
    id: str
    restaurant_id: str
    name: str
    veg_type: str
    jain_friendly: bool
    spice_level: Optional[int] = None
    allergens: List[str]
    price: int
    prep_minutes: int
    rating: Optional[float] = None

    class Config:
        from_attributes = True
