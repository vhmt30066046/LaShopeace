# Cache Service: cache-aside with self-written Hash Map (hot products, sessions, cart snapshots)
from dsa.hash_map import HashMap

CACHE = HashMap(2048)

def get(key):
    return CACHE.get(key)

def put(key, value):
    CACHE.put(key, value)

def delete(key):
    CACHE.delete(key)
