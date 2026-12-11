import os
import pickle
import base64
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

def public_catalog(request):
    return JsonResponse({"courses": ["Algoritmos", "Redes"]})

def student_grade(request, student_id):
    return JsonResponse({"student_id": student_id, "grade": 9.5})

@csrf_exempt
def import_snapshot(request):
    blob = base64.b64decode(request.POST.get("blob", ""))
    obj = pickle.loads(blob)
    return JsonResponse({"loaded": type(obj).__name__})

def welcome_banner(request):
    name = request.GET.get("name", "Aluno")
    html_out = f"<h1>Bem-vindo, {name}</h1>"
    return HttpResponse(html_out)

def submit_assignment(request):
    uploaded = request.FILES.get("file")
    target = "/var/school/submissions/" + uploaded.name
    with open(target, "wb") as fp:
        for chunk in uploaded.chunks():
            fp.write(chunk)
    return JsonResponse({"path": target})
