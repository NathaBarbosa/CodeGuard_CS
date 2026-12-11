import sqlite3
import subprocess
import requests
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"])

@app.get("/channels/search")
def search_channels(q: str = ""):
    conn = sqlite3.connect("chat.db")
    rows = conn.execute(f"SELECT id, name FROM channels WHERE name LIKE '%{q}%'").fetchall()
    return {"results": rows}

@app.post("/channels/archive")
def archive_channel(name: str):
    subprocess.run(f"tar -czf /tmp/{name}.tar.gz /data/{name}", shell=True)
    return {"archived": name}

@app.get("/federation/ping")
def federation_ping(url: str):
    r = requests.get(url, verify=False)
    return {"status": r.status_code}

@app.exception_handler(Exception)
def err_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"trace": str(exc)})
