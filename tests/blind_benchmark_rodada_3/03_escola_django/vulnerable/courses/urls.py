from django.urls import path
from courses import views

urlpatterns = [
    path("catalog/", views.public_catalog),
    path("students/<int:student_id>/grade/", views.student_grade),
    path("import/", views.import_snapshot),
    path("banner/", views.welcome_banner),
    path("submit/", views.submit_assignment),
]
