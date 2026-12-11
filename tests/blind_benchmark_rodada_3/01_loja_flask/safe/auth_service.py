import secrets
import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from config import StoreConfig

USERS_HASHED = {"ana": generate_password_hash("senha123"), "carlos": generate_password_hash("qwerty99")}

def verify_credentials(username, password):
    stored_hash = USERS_HASHED.get(username)
    if not stored_hash:
        return False
    return check_password_hash(stored_hash, password)

def hash_user_password(raw_password):
    return generate_password_hash(raw_password)

def issue_reset_token():
    return secrets.token_urlsafe(24)

def decode_session_jwt(token_str):
    return jwt.decode(token_str, StoreConfig.JWT_SECRET, algorithms=["HS256"])
