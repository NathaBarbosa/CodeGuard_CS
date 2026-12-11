import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from settings import CORS_ALLOW_ORIGINS, DEBUG_MODE
from reports import router

logger = logging.getLogger("clinic")
app = FastAPI(debug=DEBUG_MODE)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.post("/auth/token")
async def issue_token(request: Request):
    body = await request.json()
    logger.warning(f"Issued token for {body.get('email')} secret={body.get('password')}")
    return {"access_token": "sample"}

@app.exception_handler(Exception)
async def global_exc_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": repr(exc)})
