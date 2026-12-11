from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import ALLOW_ORIGINS
from rooms import router

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=ALLOW_ORIGINS, allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"])
app.include_router(router)
