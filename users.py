from db import db
import time
import uuid

users_db = db("users")

def get_data():
    return users_db.get_data()

def get_ids():
    return list(get_data().keys())

def get_user_data(id):
    """returns the user's dict, or None if there's no user with that id"""
    return get_data().get(id)

def get_id_from_name(name):
    """case-insensitive, ignores spaces at either end ("ethan " finds "Ethan")"""
    name = name.strip().lower()
    data = get_data()
    for id in data:
        if data[id]['name'].strip().lower() == name:
            return id


def public_profile(user):
    """The parts of a user everyone is allowed to see (no creation_time etc.)"""
    return {
        "id": user["id"],
        "name": user["name"],
        "preferences": user["preferences"],
        "ss_participant": user["ss_participant"],
    }

def get_everyone():
    """everyone's public profile, in the order they signed up"""
    everyone = sorted(get_data().values(), key=lambda u: u.get("creation_time", 0))
    return [public_profile(u) for u in everyone]

def get_names():
    """{id: name} for everyone"""
    return {id: u["name"] for id, u in get_data().items()}


def add_user(name,ss_participant:bool,preferences:dict):
    """Returns the new user's id, or False if the name is taken.
    Raises ValueError if the name is empty."""
    name = str(name or "").strip()
    if not name:
        raise ValueError("Please enter your name.")

    users_data = get_data()
    if get_id_from_name(name):
        print(f"user already exists!!: {name}")
        return False
    
    new_id = str(uuid.uuid4())
    users_data[new_id] = {
        "preferences" : preferences,
        "creation_time" : time.time(),
        "id" : new_id,
        "name" : name,
        "ss_participant" : ss_participant
    }

    users_db.save()
    return new_id  # still truthy, so `if add_user(...)` keeps working