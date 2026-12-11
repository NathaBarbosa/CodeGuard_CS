import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

ORDERS = {101: {"customer_id": 5, "address": "Rua A, 12"}}

def track_order(request, order_id):
    order = ORDERS.get(order_id)
    return JsonResponse({"order": order})

def driver_manifest(request):
    return JsonResponse({"orders": list(ORDERS.keys())})

@csrf_exempt
def cancel_order(request):
    oid = int(request.POST.get("order_id", 0))
    ORDERS.pop(oid, None)
    return JsonResponse({"cancelled": oid})

def upload_receipt(request):
    doc = request.FILES.get("receipt")
    path = "/var/delivery/receipts/" + doc.name
    with open(path, "wb") as f:
        for c in doc.chunks():
            f.write(c)
    return JsonResponse({"saved": path})
