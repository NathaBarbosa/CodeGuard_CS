import hashlib
import random
import jwt
from config import StoreConfig

USERS_PLAIN = {"ana": "senha123", "carlos": "qwerty99"}

def verify_credentials(username, password):
    if username in USERS_PLAIN and USERS_PLAIN[username] == password:
        return True
    return False

def hash_user_password(raw_password):
    digest = hashlib.md5(raw_password.encode("utf-8")).hexdigest()
    return digest

def issue_reset_token():
    token = str(random.randint(100000, 999999))
    return token

def decode_session_jwt(token_str):
    payload = jwt.decode(token_str, options={"verify_signature": False})
    return payload
