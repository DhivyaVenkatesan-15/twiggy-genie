
from sqlalchemy import Column, String, Float, Boolean, Text, Integer

from app.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String(50), primary_key=True)
    name = Column(String(200), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    address = Column(String(500), nullable=True)

    cuisine = Column(String(200), nullable=True)
    rating = Column(Float, nullable=True)

    price_band = Column(Integer, nullable=True)
    price_for_two = Column(Integer, nullable=True)

    is_veg = Column(Boolean, default=False)
    is_open = Column(Boolean, default=True)

    description = Column(Text, nullable=True)

    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    delivery_radius_km = Column(Float, nullable=True)
