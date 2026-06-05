import uuid

from django.conf import settings
from django.db import models


class HITLReview(models.Model):
    class Decision(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        MODIFIED = "modified", "Modified"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey("jobs.ResearchJob", on_delete=models.CASCADE, related_name="hitl_reviews")
    triggered_by = models.CharField(max_length=100)
    agent_output = models.JSONField()
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hitl_reviews",
    )
    decision = models.CharField(max_length=20, choices=Decision.choices, default=Decision.PENDING)
    reviewer_note = models.TextField(blank=True)
    modified_output = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.triggered_by}:{self.decision}"
