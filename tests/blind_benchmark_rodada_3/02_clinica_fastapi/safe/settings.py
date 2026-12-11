import os

HL7_API_KEY = os.environ.get("HL7_API_KEY", "")
DEBUG_MODE = os.environ.get("APP_DEBUG", "false").lower() == "true"
CORS_ALLOW_ORIGINS = ["https://app.clinica.example.com"]
