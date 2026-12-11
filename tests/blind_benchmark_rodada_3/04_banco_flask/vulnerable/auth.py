import hashlib
import jwt
from bank_config import BANK_GATEWAY_TOKEN

def hash_passcode(pin):
    return hashlib.md5(pin.encode()).hexdigest()

def verify_token(token):
    return jwt.decode(token, BANK_GATEWAY_TOKEN, verify=False)
