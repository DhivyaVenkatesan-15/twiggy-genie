\# Twiggy Genie



AI-powered food ordering platform that allows users to discover restaurants, browse menus, manage carts, and place orders through an MCP-based integration.



\## Features



\- User registration and login using JWT authentication.

\- Restaurant search by city, cuisine, and rating.

\- Menu browsing.

\- Cart management.

\- Order preview and confirmation.

\- Order tracking and cancellation.

\- Diet and allergen validation.

\- Automatic order status simulation.

\- MCP server with 8 tools.



\## Technology Stack



\- Python

\- FastAPI

\- SQLAlchemy

\- SQLite

\- JWT Authentication

\- Model Context Protocol (MCP)

\- Pydantic



\## MCP Tools



1\. search\_restaurants

2\. get\_menu

3\. add\_to\_cart

4\. view\_cart

5\. preview\_order

6\. place\_order

7\. track\_order

8\. cancel\_order



\## Run Backend



```bash

cd backend

python -m uvicorn app.main:app --reload

```



API documentation: http://127.0.0.1:8000/docs



\## Run MCP Server



From the project root:



```bash

python -m mcp\_server.server

```



\## MCP Connection Test



```bash

python -m mcp\_server.test\_connection

```



\## Project Status



Backend APIs and all 8 MCP tools have been implemented and connection-tested.



\*\*Note:\*\* The natural-language AI agent, web frontend, and 25-intent evaluation suite are not yet completed.



