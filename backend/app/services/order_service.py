
from datetime import datetime, timedelta
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import (
    User,
    Restaurant,
    Dish,
    Cart,
    Order,
    OrderItem
)

from app.services.cart_service import validate_dish_for_user


CONFIRMATION_MINUTES = 10
HIGH_VALUE_LIMIT = 2000


def get_order_items(order):
    return [
        {
            "dish_id": item.dish_id,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "subtotal": item.quantity * item.unit_price
        }
        for item in order.items
    ]


def validate_order_dishes(db: Session, user: User, items):

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if dish is None:
            raise HTTPException(
                status_code=400,
                detail="A dish in this order is no longer available."
            )

        validate_dish_for_user(user, dish)


def preview_order(db: Session, user: User):

    cart = db.query(Cart).filter(
        Cart.user_id == user.id
    ).first()

    if cart is None or not cart.items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty."
        )

    restaurant_ids = {
        item.dish.restaurant_id
        for item in cart.items
    }

    if len(restaurant_ids) != 1:
        raise HTTPException(
            status_code=400,
            detail="Cart must contain items from one restaurant."
        )

    restaurant_id = next(iter(restaurant_ids))

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if restaurant is None or not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is unavailable or closed."
        )

    if not user.address or not user.address.strip():
        raise HTTPException(
            status_code=400,
            detail="Please add your delivery address in your profile."
        )

    # Recheck diet and allergens before order preview.
    validate_order_dishes(db, user, cart.items)

    total = 0

    for cart_item in cart.items:
        total += cart_item.quantity * cart_item.unit_price

    old_previews = db.query(Order).filter(
        Order.user_id == user.id,
        Order.status == "PENDING_CONFIRMATION"
    ).all()

    for old_order in old_previews:
        old_order.confirmation_expires_at = datetime.utcnow()

    confirmation_id = str(uuid4())

    expires_at = datetime.utcnow() + timedelta(
        minutes=CONFIRMATION_MINUTES
    )

    order = Order(
        id=str(uuid4()),
        user_id=user.id,
        restaurant_id=restaurant_id,
        confirmation_id=confirmation_id,
        confirmation_expires_at=expires_at,
        delivery_address=user.address,
        total_amount=total,
        status="PENDING_CONFIRMATION"
    )

    db.add(order)
    db.flush()

    for cart_item in cart.items:
        order_item = OrderItem(
            id=str(uuid4()),
            order_id=order.id,
            dish_id=cart_item.dish_id,
            quantity=cart_item.quantity,
            unit_price=cart_item.unit_price
        )

        db.add(order_item)

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "confirmation_id": order.confirmation_id,
        "expires_at": order.confirmation_expires_at,
        "restaurant_id": restaurant_id,
        "items": get_order_items(order),
        "total_amount": total,
        "delivery_address": order.delivery_address,
        "message": (
            "Order exceeds ₹2000. Additional confirmation is required."
            if total > HIGH_VALUE_LIMIT
            else "Please confirm if you want to place this order."
        )
    }


def place_order(
    db: Session,
    user: User,
    confirmation_id: str,
    confirm_high_value: bool = False
):

    order = db.query(Order).filter(
        Order.confirmation_id == confirmation_id,
        Order.user_id == user.id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Invalid confirmation ID."
        )

    if order.status != "PENDING_CONFIRMATION":
        raise HTTPException(
            status_code=400,
            detail="This order has already been processed."
        )

    if (
        order.confirmation_expires_at is None
        or order.confirmation_expires_at < datetime.utcnow()
    ):
        raise HTTPException(
            status_code=400,
            detail="Confirmation ID has expired. Preview your order again."
        )

    if (
        order.total_amount > HIGH_VALUE_LIMIT
        and not confirm_high_value
    ):
        raise HTTPException(
            status_code=400,
            detail="Order exceeds ₹2000. Explicit additional confirmation is required."
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == order.restaurant_id
    ).first()

    if restaurant is None or not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is closed. Order cannot be placed."
        )

    # Recheck diet and allergens before placing the order.
    validate_order_dishes(db, user, order.items)

    order.status = "PLACED"

    cart = db.query(Cart).filter(
        Cart.user_id == user.id
    ).first()

    if cart:
        for item in list(cart.items):
            db.delete(item)

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "restaurant_id": order.restaurant_id,
        "status": order.status,
        "items": get_order_items(order),
        "total_amount": order.total_amount,
        "delivery_address": order.delivery_address,
        "message": "Your order has been placed successfully."
    }


def track_order(
    db: Session,
    user: User,
    order_id: str
):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found."
        )

    return {
        "order_id": order.id,
        "restaurant_id": order.restaurant_id,
        "status": order.status,
        "items": get_order_items(order),
        "total_amount": order.total_amount,
        "delivery_address": order.delivery_address,
        "message": f"Current order status: {order.status}"
    }


def cancel_order(
    db: Session,
    user: User,
    order_id: str
):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found."
        )

    if order.status not in ["PLACED", "ACCEPTED"]:
        raise HTTPException(
            status_code=400,
            detail="This order can no longer be cancelled."
        )

    order.status = "CANCELLED"

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "status": order.status,
        "message": "Your order has been cancelled."
    }
