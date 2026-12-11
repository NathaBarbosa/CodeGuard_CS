import os
import jwt
from werkzeug.security import generate_password_hash
from bank_config import BANK_GATEWAY_TOKEN

ADMIN_HASH = generate_password_hash(os.environ.get("BANK_ADMIN_PASS", "fallback-dev-pass"))

def hash_passcode(pin):
    return generate_password_hash(pin)

def verify_token(token):
    return jwt.decode(token, BANK_GATEWAY_TOKEN, algorithms=["HS256"])
