
import asyncio

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models

from app.database import create_tables
from app.routers import auth, restaurants, cart, orders, profile
from app.routers.auth import eval_router
from app.simulator.order_simulator import run_order_simulator


app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering backend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

simulator_task = None


@app.on_event("startup")
async def startup():
    global simulator_task

    create_tables()

    simulator_task = asyncio.create_task(
        run_order_simulator()
    )


@app.on_event("shutdown")
async def shutdown():
    global simulator_task

    if simulator_task:
        simulator_task.cancel()

        try:
            await simulator_task
        except asyncio.CancelledError:
            pass


# Register API routers
app.include_router(auth.router)
app.include_router(eval_router)
app.include_router(restaurants.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(profile.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
