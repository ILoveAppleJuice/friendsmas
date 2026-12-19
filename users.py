from db import db
import os
import time
import uuid

users_db = db("users")

# Profile pictures: static/images/people/<user id>.<jpg|jpeg|png|webp|gif>
PHOTO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "images", "people")
PHOTO_URL = "/static/images/people/"
PHOTO_TYPES = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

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


def get_photos():
    """{user id: photo URL} for everyone who has a picture in static/images/people.
    Read fresh each call, so a photo you drop in shows up without a restart.
    The ?v=<time> on the end changes when you replace a photo, so phones
    don't keep showing the old one from their cache."""
    photos = {}
    if not os.path.isdir(PHOTO_DIR):
        return photos
    for filename in os.listdir(PHOTO_DIR):
        id, ext = os.path.splitext(filename)
        if ext.lower() in PHOTO_TYPES:
            changed = int(os.path.getmtime(os.path.join(PHOTO_DIR, filename)))
            photos[id] = f"{PHOTO_URL}{filename}?v={changed}"
    return photos

def get_photo(id):
    """this user's photo URL, or None (the pages then show the sky picture)"""
    return get_photos().get(id)


def public_profile(user, photo=None):
    """The parts of a user everyone is allowed to see (no creation_time etc.)"""
    return {
        "id": user["id"],
        "name": user["name"],
        "photo": photo,
        "preferences": user["preferences"],
        "ss_participant": user["ss_participant"],
    }

def get_everyone():
    """everyone's public profile, in the order they signed up"""
    everyone = sorted(get_data().values(), key=lambda u: u.get("creation_time", 0))
    photos = get_photos()  # look in the folder once, not once per person
    return [public_profile(u, photos.get(u["id"])) for u in everyone]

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

if __name__ == "__main__":
    # `python users.py` (from the project folder): who needs a profile picture?
    # Name each picture <id>.jpg (or .png / .webp) and put it in static/images/people.
    photos = get_photos()
    for user in sorted(get_data().values(), key=lambda u: u["name"].lower()):
        has = "photo" if user["id"] in photos else "NO PHOTO"
        print(f"{user['name']:<20} {user['id']}  {has}")
