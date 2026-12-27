
import csv
from pathlib import Path

from app.database import Base, engine, SessionLocal
from app.models import Restaurant, Dish


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATASET_DIR = PROJECT_ROOT / "dataset"

RESTAURANTS_FILE = DATASET_DIR / "restaurants.csv"
DISHES_FILE = DATASET_DIR / "dishes.csv"


def parse_bool(value, default=False):
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in ("true", "1", "yes", "open")


def parse_optional_float(value):
    if value is None or value.strip() == "":
        return None
    return float(value)


def parse_optional_int(value):
    if value is None or value.strip() == "":
        return None
    return int(float(value))


def parse_allergens(value):
    if not value or not value.strip():
        return []
    return [
        item.strip().lower()
        for item in value.split(";")
        if item.strip()
    ]


def import_restaurants(db):
    count = 0

    with open(RESTAURANTS_FILE, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            restaurant_id = row["id"].strip()

            restaurant = db.get(Restaurant, restaurant_id)

            if restaurant is None:
                restaurant = Restaurant(id=restaurant_id)
                db.add(restaurant)

            restaurant.name = row["name"].strip()
            restaurant.city = row["city"].strip()
            restaurant.cuisine = row.get("cuisine", "").strip()
            restaurant.description = row.get("description", "").strip()
            restaurant.latitude = parse_optional_float(row.get("lat"))
            restaurant.longitude = parse_optional_float(row.get("lng"))
            restaurant.rating = parse_optional_float(row.get("rating"))
            restaurant.price_band = parse_optional_int(row.get("price_band"))
            restaurant.is_open = parse_bool(row.get("is_open"), True)

            count += 1

    return count


def import_dishes(db):
    count = 0

    with open(DISHES_FILE, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            dish_id = row["id"].strip()

            dish = db.get(Dish, dish_id)

            if dish is None:
                dish = Dish(id=dish_id)
                db.add(dish)

            dish.restaurant_id = row["restaurant_id"].strip()
            dish.name = row["name"].strip()
            dish.veg_type = row["veg_type"].strip().lower()
            dish.jain_friendly = parse_bool(row.get("jain_friendly"), False)
            dish.spice_level = parse_optional_int(row.get("spice_level"))
            dish.allergens = parse_allergens(row.get("allergens"))
            dish.price = int(float(row["price"]))
            dish.prep_minutes = int(float(row["prep_minutes"]))
            dish.rating = parse_optional_float(row.get("rating"))

            count += 1

    return count


def main():
    if not RESTAURANTS_FILE.exists():
        raise FileNotFoundError(f"Missing dataset: {RESTAURANTS_FILE}")

    if not DISHES_FILE.exists():
        raise FileNotFoundError(f"Missing dataset: {DISHES_FILE}")

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        restaurant_count = import_restaurants(db)
        db.flush()

        dish_count = import_dishes(db)

        db.commit()

        print("Dataset imported successfully!")
        print(f"Restaurants imported: {restaurant_count}")
        print(f"Dishes imported: {dish_count}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
