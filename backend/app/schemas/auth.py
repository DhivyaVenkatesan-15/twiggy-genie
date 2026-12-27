
from pydantic import BaseModel, Field
from typing import List, Optional


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    password: str = Field(min_length=8)
    city: str
    address: Optional[str] = None
    diet: str = "nonveg"
    allergens: List[str] = []
    budget: int = 500


class LoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    city: str
    address: Optional[str] = None
    diet: str
    allergens: List[str]
    budget: int

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
