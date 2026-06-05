from rest_framework import serializers

from .models import ResearchJob, UploadedDocument


class ResearchJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearchJob
        fields = ("id", "title", "query", "domain", "status", "created_at")
        read_only_fields = ("id", "status", "created_at")


class UploadedDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = UploadedDocument
        fields = ("id", "filename", "embedded", "created_at")
        read_only_fields = fields
