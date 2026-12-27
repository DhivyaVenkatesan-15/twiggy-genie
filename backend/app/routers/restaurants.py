
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Restaurant, Dish
from app.schemas.restaurant import (
    RestaurantResponse,
    DishResponse
)

router = APIRouter(prefix="/api/restaurants", tags=["Restaurants"])


@router.get("/", response_model=list[RestaurantResponse])
def search_restaurants(
    city: Optional[str] = None,
    cuisine: Optional[str] = None,
    min_rating: Optional[float] = None,
    is_open: Optional[bool] = None,
    db: Session = Depends(get_db)
):

    query = db.query(Restaurant)

    if city:
        query = query.filter(
            Restaurant.city.ilike(f"%{city}%")
        )

    if cuisine:
        query = query.filter(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    if min_rating is not None:
        query = query.filter(
            Restaurant.rating >= min_rating
        )

    if is_open is not None:
        query = query.filter(
            Restaurant.is_open == is_open
        )

    return query.order_by(Restaurant.rating.desc()).all()


@router.get("/{restaurant_id}", response_model=RestaurantResponse)
def get_restaurant(
    restaurant_id: str,
    db: Session = Depends(get_db)
):

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return restaurant


@router.get("/{restaurant_id}/menu", response_model=list[DishResponse])
def get_menu(
    restaurant_id: str,
    veg_type: Optional[str] = None,
    db: Session = Depends(get_db)
):

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    query = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    )

    if veg_type:
        query = query.filter(
            Dish.veg_type == veg_type.lower()
        )

    return query.order_by(Dish.rating.desc()).all()
