import os
import re
import json
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File
from schemas import WebhookInput

router = APIRouter()
ROOMS = {1: {"owner": 10, "topic": "Geral"}, 2: {"owner": 20, "topic": "Diretoria"}}

def require_user(request: Request):
    uid = request.headers.get("X-User-Id")
    if not uid:
        raise HTTPException(status_code=401, detail="Auth required")
    return int(uid)

@router.get("/rooms/{room_id}/messages")
async def get_room_messages(room_id: int, uid: int = Depends(require_user)):
    return {"room": ROOMS.get(room_id), "messages": []}

@router.get("/rooms/{room_id}/secret-notes")
async def get_secret_notes(room_id: int, uid: int = Depends(require_user)):
    room = ROOMS.get(room_id)
    if not room or room["owner"] != uid:
        raise HTTPException(status_code=403, detail="Forbidden")
    return {"notes": room}

@router.post("/rooms/restore")
async def restore_room_backup(request: Request, uid: int = Depends(require_user)):
    data = await request.json()
    state = json.loads(data.get("archive", "{}"))
    return {"restored": isinstance(state, dict)}

@router.post("/rooms/webhook")
async def incoming_webhook(payload: WebhookInput, uid: int = Depends(require_user)):
    return {"forwarding_to": str(payload.callback_url)}

@router.post("/rooms/attachment")
async def upload_attachment(file: UploadFile = File(...), uid: int = Depends(require_user)):
    if file.content_type not in {"image/png", "image/jpeg", "application/pdf"}:
        raise HTTPException(status_code=400, detail="Invalid file type")
    clean_name = re.sub(r"[^a-zA-Z0-9._-]", "_", os.path.basename(file.filename or "file.bin"))
    save_path = os.path.join("/srv/chat/files", clean_name)
    with open(save_path, "wb") as out:
        out.write(await file.read())
    return {"file": save_path}
