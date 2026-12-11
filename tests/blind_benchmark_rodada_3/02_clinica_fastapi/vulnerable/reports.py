import os
import subprocess
import yaml
from fastapi import APIRouter, Request, UploadFile, File

router = APIRouter()

@router.get("/patients/{patient_id}/summary")
async def patient_summary(patient_id: int):
    return {"patient_id": patient_id, "status": "active"}

@router.post("/import-schedule")
async def import_schedule(request: Request):
    raw_body = await request.body()
    parsed = yaml.load(raw_body.decode("utf-8"), Loader=yaml.Loader)
    return {"imported": len(parsed) if isinstance(parsed, list) else 1}

@router.post("/run-formula")
async def run_formula(payload: dict):
    expr = payload.get("formula", "1 + 1")
    result = eval(expr)
    return {"result": result}

@router.post("/export-pdf")
async def export_pdf(payload: dict):
    doc_name = payload.get("doc", "report")
    cmd = f"wkhtmltopdf /tmp/{doc_name}.html /tmp/{doc_name}.pdf"
    subprocess.Popen(cmd, shell=True)
    return {"queued": doc_name}

@router.post("/exams/{exam_id}/upload")
async def upload_exam(exam_id: str, file: UploadFile = File(...)):
    dest = os.path.join("/var/clinic/uploads", file.filename)
    content = await file.read()
    with open(dest, "wb") as fh:
        fh.write(content)
    return {"saved": dest}
