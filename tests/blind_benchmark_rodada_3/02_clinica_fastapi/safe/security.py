import secrets
from passlib.context import CryptContext
from jose import jwt

SECRET_KEY = "clinic-jwt-secret"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def make_legacy_pin_hash(pin: str) -> str:
    return pwd_context.hash(pin)

def generate_otp_code() -> str:
    return str(secrets.randbelow(9000) + 1000)

def parse_unverified_claim(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
