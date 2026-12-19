from db import db
import time
import uuid

DATA_FILE = "fooddata"
DATA_TEMPLATE = "foodtemplate"

food_db = db(DATA_FILE,DATA_TEMPLATE)


def sync_categories():
    """The categories in config are the real list (the page draws those).
    Makes sure each one has a dish list, and removes EMPTY lists for
    categories that aren't in config anymore, e.g. after renaming one.
    A list with dishes in it is never removed."""
    data = food_db.get_data()
    categories = data.setdefault("config", {}).setdefault("categories", {})
    lists = data.setdefault("signup_list", {})
    changed = False
    for name in categories:
        if name not in lists:
            lists[name] = []
            changed = True
    for name in [n for n in lists if n not in categories and not lists[n]]:
        del lists[name]
        changed = True
    if changed:
        food_db.save()

sync_categories()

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
    return list(get_food_data()["config"]["categories"].keys())


def add_dish(person_id, category, title, description=""):
    """Adds a dish to `category` for `person_id`. Returns the new dish.
    Raises ValueError if the category doesn't exist or the title is empty."""
    signup_list = get_food_data()["signup_list"]
    title = str(title or "").strip()
    description = str(description or "").strip()

    if category not in get_categories():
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
