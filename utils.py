import json
import os
from config import Config

def cache_data(key, data):
    cache_file = os.path.join(Config.CACHE_DIR, f'{key}.json')
    with open(cache_file, 'w') as f:
        json.dump(data, f)

def get_cached_data(key):
    cache_file = os.path.join(Config.CACHE_DIR, f'{key}.json')
    if os.path.exists(cache_file):
        with open(cache_file, 'r') as f:
            return json.load(f)
    return None