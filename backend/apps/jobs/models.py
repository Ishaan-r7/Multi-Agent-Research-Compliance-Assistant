import uuid

from django.conf import settings
from django.db import models


class ResearchJob(models.Model):
    class Domain(models.TextChoices):
        HIPAA = "HIPAA", "HIPAA"
        SOC2 = "SOC2", "SOC2"
        GDPR = "GDPR", "GDPR"
        GENERAL = "General", "General"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        RUNNING = "running", "Running"
        AWAITING_REVIEW = "awaiting_review", "Awaiting Review"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="research_jobs")
    title = models.CharField(max_length=255)
    query = models.TextField()
    domain = models.CharField(max_length=20, choices=Domain.choices, default=Domain.GENERAL)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.title


class UploadedDocument(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(ResearchJob, on_delete=models.CASCADE, related_name="documents")
    file = models.FileField(upload_to="documents/")
    filename = models.CharField(max_length=255)
    content_text = models.TextField(blank=True)
    embedded = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.filename


class AgentEvent(models.Model):
    class AgentName(models.TextChoices):
        PLANNER = "planner", "Planner"
        RETRIEVER = "retriever", "Retriever"
        ANALYST = "analyst", "Analyst"
        VERIFIER = "verifier", "Verifier"
        HITL = "hitl", "HITL"

    class EventType(models.TextChoices):
        STARTED = "started", "Started"
        COMPLETED = "completed", "Completed"
        INTERRUPTED = "interrupted", "Interrupted"
        ERROR = "error", "Error"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(ResearchJob, on_delete=models.CASCADE, related_name="agent_events")
    agent_name = models.CharField(max_length=20, choices=AgentName.choices)
    event_type = models.CharField(max_length=20, choices=EventType.choices)
    payload = models.JSONField(default=dict)
    confidence = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.agent_name}:{self.event_type}"
