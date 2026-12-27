
import httpx

from mcp_server.auth import get_auth_headers

API_BASE_URL = "http://127.0.0.1:8000"


async def api_request(method, path, access_token, data=None, params=None):
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.request(
                method=method,
                url=f"{API_BASE_URL}{path}",
                headers=get_auth_headers(access_token),
                json=data,
                params=params
            )

            response.raise_for_status()
            return response.json()

    except httpx.HTTPStatusError as error:
        return {
            "error": True,
            "status_code": error.response.status_code,
            "message": error.response.text
        }

    except Exception as error:
        return {
            "error": True,
            "message": str(error)
        }


async def search_restaurants(
    access_token: str,
    city: str = None,
    cuisine: str = None,
    min_rating: float = None
):
    params = {}

    if city:
        params["city"] = city
    if cuisine:
        params["cuisine"] = cuisine
    if min_rating is not None:
        params["min_rating"] = min_rating

    return await api_request(
        "GET", "/api/restaurants/", access_token, params=params
    )


async def get_menu(access_token: str, restaurant_id: str):
    return await api_request(
        "GET",
        f"/api/restaurants/{restaurant_id}/menu",
        access_token
    )


async def add_to_cart(
    access_token: str,
    dish_id: str,
    quantity: int = 1
):
    return await api_request(
        "POST",
        "/api/cart/items",
        access_token,
        data={
            "dish_id": dish_id,
            "quantity": quantity
        }
    )


async def view_cart(access_token: str):
    return await api_request(
        "GET", "/api/cart/", access_token
    )


async def preview_order(access_token: str):
    return await api_request(
        "POST", "/api/orders/preview", access_token
    )


async def place_order(
    access_token: str,
    confirmation_id: str,
    confirm_high_value: bool = False
):
    return await api_request(
        "POST",
        "/api/orders/place",
        access_token,
        data={
            "confirmation_id": confirmation_id,
            "confirm_high_value": confirm_high_value
        }
    )


async def track_order(access_token: str, order_id: str):
    return await api_request(
        "GET",
        f"/api/orders/{order_id}",
        access_token
    )


async def cancel_order(access_token: str, order_id: str):
    return await api_request(
        "POST",
        f"/api/orders/{order_id}/cancel",
        access_token
    )
