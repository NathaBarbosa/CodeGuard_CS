import re
import sqlite3
import subprocess
import requests
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["https://chat.example.com"])

@app.get("/channels/search")
def search_channels(q: str = ""):
    conn = sqlite3.connect("chat.db")
    rows = conn.execute("SELECT id, name FROM channels WHERE name LIKE ?", (f"%{q}%",)).fetchall()
    return {"results": rows}

@app.post("/channels/archive")
def archive_channel(name: str):
    safe = re.sub(r"[^a-zA-Z0-9_-]", "", name)
    if not safe:
        raise HTTPException(status_code=400, detail="Invalid channel name")
    subprocess.run(["tar", "-czf", f"/tmp/{safe}.tar.gz", f"/data/{safe}"], check=True)
    return {"archived": safe}

@app.get("/federation/ping")
def federation_ping(url: str):
    if not url.startswith("https://federation.example.com/"):
        raise HTTPException(status_code=400, detail="Untrusted host")
    r = requests.get(url, timeout=5)
    return {"status": r.status_code}

@app.exception_handler(Exception)
def err_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"trace": "internal error"})
