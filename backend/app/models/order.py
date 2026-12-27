
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False
    )

    restaurant_id = Column(
        String(50),
        ForeignKey("restaurants.id"),
        nullable=False
    )

    confirmation_id = Column(String(100), unique=True, nullable=True)
    confirmation_expires_at = Column(DateTime(timezone=True), nullable=True)

    delivery_address = Column(String(500), nullable=False)
    total_amount = Column(Integer, nullable=False, default=0)

    status = Column(String(50), nullable=False, default="PLACED")

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )

    restaurant = relationship("Restaurant")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    order_id = Column(
        String(36),
        ForeignKey("orders.id"),
        nullable=False
    )

    dish_id = Column(
        String(50),
        ForeignKey("dishes.id"),
        nullable=False
    )

    quantity = Column(Integer, nullable=False)
    unit_price = Column(Integer, nullable=False)

    order = relationship("Order", back_populates="items")
    dish = relationship("Dish")
