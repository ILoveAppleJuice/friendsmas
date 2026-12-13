from db import db
import users
import random

DATA_FILE = "ssdata"
DATA_TEMPLATE = "sstemplate"

ss_db = db(DATA_FILE,DATA_TEMPLATE)

def assign_people(ids:list[str]):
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

    print(pairs)