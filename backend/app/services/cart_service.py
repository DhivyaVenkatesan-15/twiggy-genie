
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import User, Restaurant, Dish, Cart, CartItem


def get_or_create_cart(db: Session, user: User):
    cart = db.query(Cart).filter(
        Cart.user_id == user.id
    ).first()

    if cart is None:
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)

    return cart


def validate_dish_for_user(user: User, dish: Dish):

    diet = (user.diet or "nonveg").lower().strip()
    veg_type = (dish.veg_type or "").lower().strip()

    if diet == "veg" and veg_type != "veg":
        raise HTTPException(
            status_code=400,
            detail="This dish is not suitable for your vegetarian preference."
        )

    if diet == "jain":
        if not dish.jain_friendly or veg_type != "veg":
            raise HTTPException(
                status_code=400,
                detail="This dish is not suitable for your Jain preference."
            )

    if diet == "eggetarian" and veg_type not in ["veg", "egg"]:
        raise HTTPException(
            status_code=400,
            detail="This dish is not suitable for your eggetarian preference."
        )

    user_allergens = {
        str(item).strip().lower()
        for item in (user.allergens or [])
        if item
    }

    dish_allergens = {
        str(item).strip().lower()
        for item in (dish.allergens or [])
        if item
    }

    conflicts = user_allergens.intersection(dish_allergens)

    if conflicts:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "This dish contains an allergen from your profile.",
                "allergens": sorted(conflicts)
            }
        )


def get_cart_response(db: Session, user: User):

    cart = get_or_create_cart(db, user)

    items = []
    total_amount = 0
    restaurant_id = None
    item_count = 0

    for cart_item in cart.items:

        dish = cart_item.dish

        subtotal = cart_item.quantity * cart_item.unit_price

        items.append({
            "id": cart_item.id,
            "dish_id": dish.id,
            "dish_name": dish.name,
            "restaurant_id": dish.restaurant_id,
            "quantity": cart_item.quantity,
            "unit_price": cart_item.unit_price,
            "subtotal": subtotal,
            "allergens": dish.allergens or []
        })

        total_amount += subtotal
        item_count += cart_item.quantity
        restaurant_id = dish.restaurant_id

    return {
        "cart_id": cart.id,
        "restaurant_id": restaurant_id,
        "items": items,
        "total_amount": total_amount,
        "item_count": item_count
    }


def add_item_to_cart(
    db: Session,
    user: User,
    dish_id: str,
    quantity: int
):

    if quantity < 1 or quantity > 20:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be between 1 and 20."
        )

    dish = db.query(Dish).filter(
        Dish.id == dish_id
    ).first()

    if dish is None:
        raise HTTPException(
            status_code=404,
            detail="Dish not found."
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == dish.restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found."
        )

    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="This restaurant is currently closed."
        )

    validate_dish_for_user(user, dish)

    cart = get_or_create_cart(db, user)

    for existing_item in cart.items:
        if existing_item.dish.restaurant_id != dish.restaurant_id:
            raise HTTPException(
                status_code=400,
                detail="Your cart already contains items from another restaurant. Clear the cart before choosing another restaurant."
            )

    existing_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish.id
    ).first()

    if existing_item:
        if existing_item.quantity + quantity > 20:
            raise HTTPException(
                status_code=400,
                detail="Maximum quantity for one dish is 20."
            )

        existing_item.quantity += quantity

    else:
        cart_item = CartItem(
            cart_id=cart.id,
            dish_id=dish.id,
            quantity=quantity,
            unit_price=dish.price
        )

        db.add(cart_item)

    db.commit()

    return get_cart_response(db, user)


def update_cart_item(
    db: Session,
    user: User,
    item_id: str,
    quantity: int
):

    if quantity < 1 or quantity > 20:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be between 1 and 20."
        )

    cart = get_or_create_cart(db, user)

    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found."
        )

    validate_dish_for_user(user, item.dish)

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == item.dish.restaurant_id
    ).first()

    if restaurant is None or not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="This restaurant is currently unavailable."
        )

    item.quantity = quantity

    db.commit()

    return get_cart_response(db, user)


def remove_cart_item(
    db: Session,
    user: User,
    item_id: str
):

    cart = get_or_create_cart(db, user)

    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found."
        )

    db.delete(item)
    db.commit()

    return get_cart_response(db, user)
