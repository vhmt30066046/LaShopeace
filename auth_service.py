# User Authorization and Session Service: registration, login, and tokens stored in a Hash Map
import hashlib, secrets
from dsa.hash_map import HashMap
import data.database as db

SESSIONS = HashMap(256)
ADMIN_USER = "admin"
ADMIN_PASS = "12345678"

def _hash(p):
    return hashlib.sha256(p.encode()).hexdigest()

def register(u, p):
    if u == "" or p == "" or u == ADMIN_USER:
        return "Invalid username"
    if db.q("SELECT username FROM users WHERE username=?", (u,)) != []:
        return "Username taken"
    db.q("INSERT INTO users VALUES(?,?)", (u, _hash(p)))
    return None

def login(u, p):
    if u == ADMIN_USER and p == ADMIN_PASS:
        role = "admin"
    elif db.q("SELECT username FROM users WHERE username=? AND pw=?", (u, _hash(p))) != []:
        role = "user"
    else:
        return None
    t = secrets.token_hex(16)
    SESSIONS.put(t, [u, role])
    return {"token": t, "role": role, "user": u}

def session_for(token):
    return SESSIONS.get(token)
