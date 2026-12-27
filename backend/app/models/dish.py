

from sqlalchemy import Column, String, Integer, Float, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String(50), primary_key=True)

    restaurant_id = Column(
        String(50),
        ForeignKey("restaurants.id"),
        nullable=False,
        index=True
    )

    name = Column(String(200), nullable=False)
    veg_type = Column(String(30), nullable=False)
    jain_friendly = Column(Boolean, default=False)
    spice_level = Column(Integer, nullable=True)
    allergens = Column(JSON, nullable=False, default=list)
    price = Column(Integer, nullable=False)
    prep_minutes = Column(Integer, nullable=False)
    rating = Column(Float, nullable=True)

    restaurant = relationship("Restaurant")
