from rest_framework import serializers

from .models import ComplianceReport


class ComplianceReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplianceReport
        fields = [
            "id",
            "job",
            "executive_summary",
            "findings",
            "recommendations",
            "citations",
            "confidence_score",
            "hitl_interventions",
            "created_at",
        ]
        read_only_fields = fields
