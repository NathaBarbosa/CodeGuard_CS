from django.urls import path
from orders import views

urlpatterns = [
    path("track/<int:order_id>/", views.track_order),
    path("manifest/", views.driver_manifest),
    path("cancel/", views.cancel_order),
    path("receipt/", views.upload_receipt),
]
