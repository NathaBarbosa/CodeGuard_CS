import os

class StoreConfig:
    STRIPE_API_KEY = os.environ.get("STRIPE_API_KEY", "")
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    JWT_SECRET = os.environ.get("JWT_SECRET", "")
