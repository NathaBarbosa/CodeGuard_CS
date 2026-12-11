import os

BANK_GATEWAY_TOKEN = os.environ.get("BANK_GATEWAY_TOKEN", "")
DEBUG = os.environ.get("BANK_DEBUG", "false").lower() == "true"
