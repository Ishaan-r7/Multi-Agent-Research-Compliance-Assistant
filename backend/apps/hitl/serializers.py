from rest_framework import serializers

from .models import HITLReview


class HITLReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = HITLReview
        fields = (
            "id",
            "job",
            "triggered_by",
            "agent_output",
            "decision",
            "reviewer_note",
            "modified_output",
            "created_at",
            "resolved_at",
        )
        read_only_fields = fields
