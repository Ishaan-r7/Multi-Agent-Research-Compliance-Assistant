from django.urls import path

from .views import DocumentUploadView, ResearchJobDetailView, ResearchJobListCreateView, RunJobView


urlpatterns = [
    path("jobs/", ResearchJobListCreateView.as_view(), name="job-list-create"),
    path("jobs/<uuid:pk>/", ResearchJobDetailView.as_view(), name="job-detail"),
    path("jobs/<uuid:job_id>/documents/", DocumentUploadView.as_view(), name="document-upload"),
    path("jobs/<uuid:job_id>/run/", RunJobView.as_view(), name="job-run"),
]
