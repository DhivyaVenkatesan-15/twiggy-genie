
from pydantic import BaseModel, Field
from typing import Optional, Literal


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, max_length=100)
    address: Optional[str] = Field(default=None, max_length=500)
    city: Optional[str] = Field(default=None, max_length=100)

    diet: Optional[
        Literal["veg", "nonveg", "jain", "eggetarian"]
    ] = None

    allergens: Optional[list[str]] = None

    budget: Optional[int] = Field(default=None, ge=1, le=100000)


class ProfileResponse(BaseModel):
    id: str
    name: str
    email: str
    address: Optional[str]
    city: str
    diet: str
    allergens: list[str]
    budget: int

    class Config:
        from_attributes = True
