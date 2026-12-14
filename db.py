#for handling reading/writing to json files
import json
import copy
import pathlib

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
        # utf-8 to match save(); Windows would otherwise read it as cp1252
        with open(self._path, 'r', encoding='utf-8') as file:
            self._data:dict = json.load(file)


    def reconcile(self, template_name):
        with open(f'./data/templates/{template_name}.json', 'r', encoding='utf-8') as file:
            template = json.load(file)
            for k in template:
                if not self._data.get(k):
                    self._data[k] = copy.deepcopy(template[k])
        self.save()

    def get_data(self):
        return self._data

    def save(self):
        with open(self._path, 'w', encoding='utf-8') as f:
            json.dump(self._data, f, ensure_ascii=False, indent=4)