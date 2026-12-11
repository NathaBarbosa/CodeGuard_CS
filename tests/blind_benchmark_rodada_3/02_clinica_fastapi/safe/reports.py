import ast
import os
import re
import subprocess
import yaml
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File
from validators import FormulaRequest

router = APIRouter()

def get_current_user(request: Request):
    auth = request.headers.get("Authorization")
    if not auth:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"user_id": 10, "role": "doctor"}

@router.get("/patients/{patient_id}/summary")
async def patient_summary(patient_id: int, current_user: dict = Depends(get_current_user)):
    return {"patient_id": patient_id, "status": "active"}

@router.post("/import-schedule")
async def import_schedule(request: Request, current_user: dict = Depends(get_current_user)):
    raw_body = await request.body()
    parsed = yaml.safe_load(raw_body.decode("utf-8"))
    return {"imported": len(parsed) if isinstance(parsed, list) else 1}

@router.post("/run-formula")
async def run_formula(payload: FormulaRequest, current_user: dict = Depends(get_current_user)):
    tree = ast.parse(payload.formula, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub, ast.Mult, ast.Div)):
            raise HTTPException(status_code=400, detail="Unsupported expression")
    result = eval(compile(tree, "<formula>", "eval"), {"__builtins__": {}}, {})
    return {"result": result}

@router.post("/export-pdf")
async def export_pdf(payload: dict, current_user: dict = Depends(get_current_user)):
    doc_name = re.sub(r"[^a-zA-Z0-9_-]", "", str(payload.get("doc", "report")))
    if not doc_name:
        raise HTTPException(status_code=400, detail="Invalid document name")
    subprocess.run(["wkhtmltopdf", f"/tmp/{doc_name}.html", f"/tmp/{doc_name}.pdf"], check=True)
    return {"queued": doc_name}

@router.post("/exams/{exam_id}/upload")
async def upload_exam(exam_id: str, file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    allowed_types = {"application/pdf", "image/png"}
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", os.path.basename(file.filename or "exam.pdf"))
    dest = os.path.join("/var/clinic/uploads", safe_name)
    content = await file.read()
    with open(dest, "wb") as fh:
        fh.write(content)
    return {"saved": dest}
