
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

MCP_URL = "http://127.0.0.1:8001/mcp"


async def call_mcp_tool(tool_name, arguments):
    try:
        async with streamablehttp_client(MCP_URL) as (
            read_stream,
            write_stream,
            get_session_id
        ):
            async with ClientSession(
                read_stream, write_stream
            ) as session:

                await session.initialize()

                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                output = []

                for item in result.content:
                    if hasattr(item, "text"):
                        output.append(item.text)

                return {
                    "success": not result.isError,
                    "result": "\n".join(output)
                }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


async def search_restaurants(access_token, city, cuisine=""):
    return await call_mcp_tool(
        "search_restaurants",
        {
            "access_token": access_token,
            "city": city,
            "cuisine": cuisine
        }
    )


async def get_menu(access_token, restaurant_id):
    return await call_mcp_tool(
        "get_menu",
        {
            "access_token": access_token,
            "restaurant_id": restaurant_id
        }
    )


async def add_to_cart(access_token, dish_id, quantity=1):
    return await call_mcp_tool(
        "add_to_cart",
        {
            "access_token": access_token,
            "dish_id": dish_id,
            "quantity": quantity
        }
    )


async def view_cart(access_token):
    return await call_mcp_tool(
        "view_cart",
        {"access_token": access_token}
    )


async def preview_order(access_token):
    return await call_mcp_tool(
        "preview_order",
        {"access_token": access_token}
    )


async def place_order(
    access_token,
    confirmation_id,
    confirm_high_value=False
):
    return await call_mcp_tool(
        "place_order",
        {
            "access_token": access_token,
            "confirmation_id": confirmation_id,
            "confirm_high_value": confirm_high_value
        }
    )


async def track_order(access_token, order_id):
    return await call_mcp_tool(
        "track_order",
        {
            "access_token": access_token,
            "order_id": order_id
        }
    )


async def cancel_order(access_token, order_id):
    return await call_mcp_tool(
        "cancel_order",
        {
            "access_token": access_token,
            "order_id": order_id
        }
    )


if __name__ == "__main__":
    print("Twiggy Genie AI Agent module loaded.")
