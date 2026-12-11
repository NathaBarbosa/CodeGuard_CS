import hashlib
import random
from jose import jwt

SECRET_KEY = "clinic-jwt-secret"

def make_legacy_pin_hash(pin: str) -> str:
    return hashlib.sha1(pin.encode()).hexdigest()

def generate_otp_code() -> str:
    return str(random.randrange(1000, 9999))

def parse_unverified_claim(token: str) -> dict:
    return jwt.get_unverified_claims(token)
