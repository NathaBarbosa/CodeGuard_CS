import os
import secrets
import jwt
from datetime import datetime, timedelta, timezone
from werkzeug.security import generate_password_hash, check_password_hash

def get_token_secret():
    secret = os.environ.get("TOKEN_SECRET")
    if not secret:
        raise RuntimeError("Missing TOKEN_SECRET")
    return secret

def hash_password(raw_password):
    return generate_password_hash(raw_password)

def verify_password(password_hash, raw_password):
    return check_password_hash(password_hash, raw_password)

def issue_reset_token(user_id):
    return secrets.token_urlsafe(24)

def build_session_jwt(username, role):
    payload = {
        "sub": username,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=4),
    }
    return jwt.encode(payload, get_token_secret(), algorithm="HS256")

def read_session_jwt(token):
    return jwt.decode(token, get_token_secret(), algorithms=["HS256"])
