
import asyncio
from datetime import datetime

from app.database import SessionLocal
from app.models import Order


STATUS_FLOW = {
    "PLACED": "ACCEPTED",
    "ACCEPTED": "PREPARING",
    "PREPARING": "OUT_FOR_DELIVERY",
    "OUT_FOR_DELIVERY": "DELIVERED",
}

STATUS_INTERVAL_SECONDS = 15


def advance_orders():
    db = SessionLocal()

    try:
        orders = db.query(Order).filter(
            Order.status.in_(list(STATUS_FLOW.keys()))
        ).all()

        now = datetime.utcnow()
        updated_count = 0

        for order in orders:
            reference_time = order.updated_at or order.created_at

            if reference_time is None:
                continue

            # SQLite may return a timezone-naive datetime.
            if reference_time.tzinfo is not None:
                reference_time = reference_time.replace(tzinfo=None)

            elapsed = (now - reference_time).total_seconds()

            if elapsed >= STATUS_INTERVAL_SECONDS:
                order.status = STATUS_FLOW[order.status]
                updated_count += 1

        if updated_count:
            db.commit()

        return updated_count

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


async def run_order_simulator():
    while True:
        try:
            advance_orders()
        except Exception as error:
            print(f"Order simulator error: {error}")

        await asyncio.sleep(5)
