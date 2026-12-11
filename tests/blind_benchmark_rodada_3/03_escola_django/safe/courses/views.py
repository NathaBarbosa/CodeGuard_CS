import os
import re
import json
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.utils.html import escape

def public_catalog(request):
    return JsonResponse({"courses": ["Algoritmos", "Redes"]})

@login_required
def student_grade(request, student_id):
    return JsonResponse({"student_id": student_id, "grade": 9.5})

@login_required
def import_snapshot(request):
    raw_json = request.POST.get("payload", "{}")
    data = json.loads(raw_json)
    return JsonResponse({"loaded": type(data).__name__})

def welcome_banner(request):
    name = escape(request.GET.get("name", "Aluno"))
    return HttpResponse(f"<h1>Bem-vindo, {name}</h1>")

@login_required
def submit_assignment(request):
    uploaded = request.FILES.get("file")
    if not uploaded or not uploaded.name.lower().endswith(".pdf"):
        return JsonResponse({"error": "invalid file"}, status=400)
    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", os.path.basename(uploaded.name))
    target = os.path.join("/var/school/submissions", safe_name)
    with open(target, "wb") as fp:
        for chunk in uploaded.chunks():
            fp.write(chunk)
    return JsonResponse({"path": target})
