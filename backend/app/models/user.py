
from sqlalchemy import Column, String, Integer, JSON, DateTime
from sqlalchemy.sql import func
import uuid

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    address = Column(String(500), nullable=True)
    city = Column(String(100), nullable=False)

    diet = Column(String(30), nullable=False, default="nonveg")
    allergens = Column(JSON, nullable=False, default=list)

    budget = Column(Integer, nullable=False, default=500)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
