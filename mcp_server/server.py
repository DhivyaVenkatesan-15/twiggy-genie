
from mcp.server.fastmcp import FastMCP

from mcp_server.tools import (
    search_restaurants as api_search_restaurants,
    get_menu as api_get_menu,
    add_to_cart as api_add_to_cart,
    view_cart as api_view_cart,
    preview_order as api_preview_order,
    place_order as api_place_order,
    track_order as api_track_order,
    cancel_order as api_cancel_order,
)

mcp = FastMCP(
    "Twiggy Genie",
    host="127.0.0.1",
    port=8001,
    stateless_http=True,
)


@mcp.tool(name="search_restaurants")
async def search_restaurants(
    access_token: str,
    city: str = "",
    cuisine: str = "",
    min_rating: float = 0,
):
    return await api_search_restaurants(
        access_token, city, cuisine, min_rating
    )


@mcp.tool(name="get_menu")
async def get_menu(access_token: str, restaurant_id: str):
    return await api_get_menu(access_token, restaurant_id)


@mcp.tool(name="add_to_cart")
async def add_to_cart(
    access_token: str,
    dish_id: str,
    quantity: int = 1,
):
    return await api_add_to_cart(access_token, dish_id, quantity)


@mcp.tool(name="view_cart")
async def view_cart(access_token: str):
    return await api_view_cart(access_token)


@mcp.tool(name="preview_order")
async def preview_order(access_token: str):
    return await api_preview_order(access_token)


@mcp.tool(name="place_order")
async def place_order(
    access_token: str,
    confirmation_id: str,
    confirm_high_value: bool = False,
):
    return await api_place_order(
        access_token, confirmation_id, confirm_high_value
    )


@mcp.tool(name="track_order")
async def track_order(access_token: str, order_id: str):
    return await api_track_order(access_token, order_id)


@mcp.tool(name="cancel_order")
async def cancel_order(access_token: str, order_id: str):
    return await api_cancel_order(access_token, order_id)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
