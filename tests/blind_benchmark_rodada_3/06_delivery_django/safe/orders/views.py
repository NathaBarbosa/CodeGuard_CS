import os
import re
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

ORDERS = {101: {"customer_id": 5, "address": "Rua A, 12"}}

@login_required
def track_order(request, order_id):
    order = ORDERS.get(order_id)
    if not order or order["customer_id"] != request.user.id:
        return JsonResponse({"error": "forbidden"}, status=403)
    return JsonResponse({"order": order})

@login_required
def driver_manifest(request):
    return JsonResponse({"orders": list(ORDERS.keys())})

@login_required
def cancel_order(request):
    oid = int(request.POST.get("order_id", 0))
    order = ORDERS.get(oid)
    if order and order["customer_id"] == request.user.id:
        ORDERS.pop(oid, None)
    return JsonResponse({"cancelled": oid})

@login_required
def upload_receipt(request):
    doc = request.FILES.get("receipt")
    if not doc or not doc.name.lower().endswith((".png", ".jpg", ".pdf")):
        return JsonResponse({"error": "invalid receipt"}, status=400)
    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", os.path.basename(doc.name))
    path = os.path.join("/var/delivery/receipts", safe_name)
    with open(path, "wb") as f:
        for c in doc.chunks():
            f.write(c)
    return JsonResponse({"saved": path})
