
import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    print("Connecting to Twiggy Genie MCP Server...")

    async with streamablehttp_client(
        "http://127.0.0.1:8001/mcp"
    ) as (read_stream, write_stream, get_session_id):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            print("\nMCP Connection Successful!")

            result = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in result.tools:
                print(f"- {tool.name}")

            print(f"\nTotal tools: {len(result.tools)}")

            if len(result.tools) == 8:
                print("\nSUCCESS: All 8 MCP tools are available!")
            else:
                print("\nWARNING: Expected 8 tools.")


if __name__ == "__main__":
    asyncio.run(main())
