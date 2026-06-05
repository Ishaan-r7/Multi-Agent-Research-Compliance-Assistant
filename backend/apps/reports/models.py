import uuid

from django.db import models


class ComplianceReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.OneToOneField("jobs.ResearchJob", on_delete=models.CASCADE, related_name="report")
    executive_summary = models.TextField()
    findings = models.JSONField()
    recommendations = models.JSONField()
    citations = models.JSONField()
    confidence_score = models.FloatField()
    hitl_interventions = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Report for {self.job_id}"
