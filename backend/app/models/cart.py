
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.database import Base


class Cart(Base):
    __tablename__ = "carts"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        unique=True
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    items = relationship(
        "CartItem",
        back_populates="cart",
        cascade="all, delete-orphan"
    )


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    cart_id = Column(
        String(36),
        ForeignKey("carts.id"),
        nullable=False
    )

    dish_id = Column(
        String(50),
        ForeignKey("dishes.id"),
        nullable=False
    )

    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Integer, nullable=False)

    cart = relationship("Cart", back_populates="items")
    dish = relationship("Dish")
