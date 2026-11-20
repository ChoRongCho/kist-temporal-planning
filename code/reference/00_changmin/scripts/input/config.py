"""JSON parsing and input validation shared by the file loaders."""

import json
from pathlib import Path

class InputError(ValueError):
    pass

def keys(value, allowed, required=()):
    if not isinstance(value, dict):
        raise InputError("Expected an object")
    if set(value) - set(allowed):
        raise InputError(f"Unsupported fields: {sorted(set(value) - set(allowed))}")
    if set(required) - set(value):
        raise InputError(f"Missing fields: {sorted(set(required) - set(value))}")

def positive_integer(value, label):
    # Integer time matches the path actually tested in upstream's STN.
    if type(value) is not int or value <= 0:
        raise InputError(f"{label} must be a positive integer")
    return value

def read_json(path):
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise InputError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(), object_pairs_hook=unique_pairs)
