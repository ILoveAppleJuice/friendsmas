from db import db
import time
import uuid

users_db = db("users")

def get_data():
    return users_db.get_data()

def get_ids():
    return list(get_data().keys())

def get_user_data(id):
    return get_data()[id]

def add_user(name,preferences:dict):
    users_data = get_data()
    if users_data.get(name):
        print(f"user already exists!!: {name}")
        return

    new_id = str(uuid.uuid4())
    users_data[new_id] = {
        "preferences" : preferences,
        "creation_time" : time.time(),
        "id" : new_id,
        "name" : name
    }

    users_db.save()