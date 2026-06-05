from django.urls import path

from . import views

urlpatterns = [
    path("reports/<uuid:job_id>/", views.ReportDetailView.as_view(), name="report-detail"),
    path("reports/<uuid:job_id>/export/", views.ReportExportView.as_view(), name="report-export"),
]
