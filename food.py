from db import db
import time
import uuid

DATA_FILE = "fooddata"
DATA_TEMPLATE = "foodtemplate"

food_db = db(DATA_FILE,DATA_TEMPLATE)

MAX_TITLE = 60
MAX_DESCRIPTION = 200


# Errors with a message that's fine to show the user.
# Bad input (unknown category, empty title) raises ValueError.
class DishNotFound(Exception):
    pass

class NotYourDish(Exception):
    pass


def get_food_data():
    """everything: {"config": {"categories": ...}, "signup_list": {category: [dish, ...]}}"""
    return food_db.get_data()

def get_categories():
    return list(get_food_data()["signup_list"].keys())


def add_dish(person_id, category, title, description=""):
    """Adds a dish to `category` for `person_id`. Returns the new dish.
    Raises ValueError if the category doesn't exist or the title is empty."""
    signup_list = get_food_data()["signup_list"]
    title = str(title or "").strip()
    description = str(description or "").strip()

    if category not in signup_list:
        raise ValueError("That category doesn't exist.")
    if not title:
        raise ValueError("Say what you're bringing.")

    dish = {
        "id": str(uuid.uuid4()),
        "PersonId": person_id,
        "Title": title[:MAX_TITLE],
        "Description": description[:MAX_DESCRIPTION],
        "Timestamp": time.strftime("%m/%d/%Y, %H:%M:%S"),
    }
    signup_list[category].append(dish)
    food_db.save()
    return dish


def remove_dish(person_id, category, dish_id):
    """Removes a dish, but only if `person_id` is the one bringing it.
    Raises DishNotFound or NotYourDish."""
    dishes = get_food_data()["signup_list"].get(category, [])

    for i, dish in enumerate(dishes):
        if dish.get("id") == dish_id:
            if dish.get("PersonId") != person_id:
                raise NotYourDish("You can only remove your own dishes.")
            dishes.pop(i)
            food_db.save()
            return

    raise DishNotFound("That dish was already removed.")
