import os
import pickle
import base64
from fastapi import APIRouter, Request, UploadFile, File

router = APIRouter()
ROOMS = {1: {"owner": 10, "topic": "Geral"}, 2: {"owner": 20, "topic": "Diretoria"}}

@router.get("/rooms/{room_id}/messages")
async def get_room_messages(room_id: int):
    return {"room": ROOMS.get(room_id), "messages": []}

@router.get("/rooms/{room_id}/secret-notes")
async def get_secret_notes(room_id: int, user_id: int):
    room = ROOMS.get(room_id)
    return {"notes": room}

@router.post("/rooms/restore")
async def restore_room_backup(request: Request):
    data = await request.json()
    raw = base64.b64decode(data["archive"])
    state = pickle.loads(raw)
    return {"restored": True}

@router.post("/rooms/webhook")
async def incoming_webhook(request: Request):
    payload = await request.json()
    target_url = payload["callback_url"]
    return {"forwarding_to": target_url}

@router.post("/rooms/attachment")
async def upload_attachment(file: UploadFile = File(...)):
    save_path = "/srv/chat/files/" + file.filename
    with open(save_path, "wb") as out:
        out.write(await file.read())
    return {"file": save_path}
