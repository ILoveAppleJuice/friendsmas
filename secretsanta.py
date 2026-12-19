from db import db
import users
import os
import random
import sys
import time
import json

DATA_FILE = "ssdata"
DATA_TEMPLATE = "sstemplate"

ss_db = db(DATA_FILE,DATA_TEMPLATE)


def get_participants():
    """
        returns all participating user ids
    """
    ret = []

    for id in users.get_data(): 
        if users.get_data()[id]["ss_participant"]:
            ret.append(id)

    return ret

def assign_people(ids:list[str]):
    # With 0 or 1 people there's no way to avoid drawing yourself, and the
    # loop below would spin forever.
    if len(ids) < 2:
        raise ValueError(f"Need at least 2 people doing Secret Santa to draw (there are {len(ids)}).")

    valid = False
    while not valid:
        pairs = list(zip(
            ids,
            random.sample(ids,len(ids))
            ))
        valid = True
        for a in pairs:
            if a[0] == a[1]:
                valid = False
                break
            
    if len(ss_db.get_data()) > 0:
        #create a backup
        os.makedirs("./data/backups", exist_ok=True)
        with open(f"./data/backups/{time.time()}.json", 'w', encoding='utf-8') as f:
            json.dump(ss_db.get_data(), f, ensure_ascii=False, indent=4)

    ss_db.get_data()["assignments"] = {}
    for pair in pairs:
        ss_db.get_data()["assignments"][pair[0]] = pair[1]
    ss_db.save()

def do_thing():
    assign_people(get_participants())

def has_drawn():
    """True once the draw has happened. Sign-ups for Secret Santa close then,
    because a new person wouldn't be in it (see signup_api in app.py)."""
    ss_db.reload()
    return bool(ss_db.get_data().get("assignments"))

def get_assignment(id):
    """returns the id of the person `id` is buying for, or None before the draw"""
    ss_db.reload()  # the draw may have been run from another script since the server started
    return ss_db.get_data().get("assignments", {}).get(id)

def get_assigned_person(id):
    """public profile of the person `id` is buying for, or None before the draw"""
    target = users.get_user_data(get_assignment(id))
    return users.public_profile(target, users.get_photo(target["id"])) if target else None


# ---------------------------------------------------------------
# Sign-up questions (preferences.json)
# ---------------------------------------------------------------

PREFERENCES_FILE = "./preferences.json"
MAX_ANSWER = 300

def load_questions():
    """The Secret Santa questions from preferences.json, in order. Read fresh
    each time, so editing the file changes the form without a restart.

    Each entry in the file is either a string (a short text answer) or an object:
        {"question": "Salty or sweet?", "options": ["Salty", "Sweet"]}   pick one
        {"question": "Anything else?", "long": true}                     big text box
    Any object can also have a "placeholder".

    Returns them all as dicts, so templates can treat them the same way.
    """
    with open(PREFERENCES_FILE, "r", encoding="utf-8") as file:
        entries = json.load(file)
    return [{"question": e} if isinstance(e, str) else e for e in entries]

def clean_answers(answers):
    """Keeps only answers to questions that are actually in preferences.json
    (and only real choices for pick-one questions), in the file's order.
    Raises ValueError if `answers` isn't a dict."""
    if not isinstance(answers, dict):
        raise ValueError("Something's wrong with the form. Try reloading the page.")

    preferences = {}
    for q in load_questions():
        answer = str(answers.get(q["question"], "")).strip()[:MAX_ANSWER]
        if "options" in q and answer not in q["options"]:
            continue
        if answer:
            preferences[q["question"]] = answer
    return preferences

if __name__ == "__main__":
    # Run the draw:  python secretsanta.py   (from the project folder)
    # The site can stay running; it picks up the new draw by itself.
    ids = get_participants()
    print(f"{len(ids)} people are doing Secret Santa:")
    for id in ids:
        print("  " + users.get_user_data(id)["name"])

    if has_drawn():
        print("\nThe draw has ALREADY happened. Drawing again gives everyone a new person,")
        print("so anyone who already looked will have seen the wrong one.")
        print("(The old draw is saved in data/backups/.)")
        if input('Type "redraw" to do it anyway: ').strip().lower() != "redraw":
            sys.exit("Cancelled. Nothing changed.")
    elif input("\nDraw now? (y/n): ").strip().lower() != "y":
        sys.exit("Cancelled. Nothing changed.")

    try:
        assign_people(ids)
    except ValueError as e:
        sys.exit(str(e))
    print("Done! Everyone can see their person on the site now.")
