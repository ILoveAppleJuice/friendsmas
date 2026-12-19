#for handling reading/writing to json files
import json
import copy
import os
import threading

# One lock for the whole app. The server answers several requests at once
# (one thread each), so anything that changes data, and every save, happens
# while holding it: two people adding a dish at the same moment then take turns
# instead of tripping over each other. app.py holds it around each API request.
lock = threading.RLock()


class db():

    def __init__(self, file_name, template_name=None):

        self.file_name = file_name
        self._path = f'./data/{file_name}.json'

        self.reload()

        if template_name:
            self.reconcile(template_name)


    def reload(self):
        """Re-read the file from disk, to pick up changes made by another
        process (e.g. running the Secret Santa draw from a separate script)."""
        with lock:
            if not os.path.exists(self._path):
                # first run (e.g. a fresh copy of the project): start empty
                self._data = {}
                return
            # utf-8 to match save(); Windows would otherwise read it as cp1252
            with open(self._path, 'r', encoding='utf-8') as file:
                self._data:dict = json.load(file)


    def reconcile(self, template_name):
        with open(f'./data/templates/{template_name}.json', 'r', encoding='utf-8') as file:
            template = json.load(file)
        changed = False
        for k in template:
            if not self._data.get(k):
                self._data[k] = copy.deepcopy(template[k])
                changed = True
        # Only save if something was missing. (Saving on every start meant a
        # second process, like the draw script, wrote its copy of every file
        # back and could undo a change the server had just made.)
        if changed or not os.path.exists(self._path):
            self.save()

    def get_data(self):
        return self._data

    def save(self):
        """Write to a temporary file, then swap it in. If the server stops
        halfway through writing, the old file is still there, whole, instead
        of a half-written one the app can't read."""
        with lock:
            os.makedirs(os.path.dirname(self._path), exist_ok=True)
            temp = self._path + '.tmp'
            with open(temp, 'w', encoding='utf-8') as f:
                json.dump(self._data, f, ensure_ascii=False, indent=4)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp, self._path)
