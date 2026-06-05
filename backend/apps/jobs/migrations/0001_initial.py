import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ResearchJob",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("title", models.CharField(max_length=255)),
                ("query", models.TextField()),
                ("domain", models.CharField(choices=[("HIPAA", "HIPAA"), ("SOC2", "SOC2"), ("GDPR", "GDPR"), ("General", "General")], default="General", max_length=20)),
                ("status", models.CharField(choices=[("pending", "Pending"), ("running", "Running"), ("awaiting_review", "Awaiting Review"), ("completed", "Completed"), ("failed", "Failed")], default="pending", max_length=20)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="research_jobs", to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="UploadedDocument",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("file", models.FileField(upload_to="documents/")),
                ("filename", models.CharField(max_length=255)),
                ("content_text", models.TextField(blank=True)),
                ("embedded", models.BooleanField(default=False)),
                ("job", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="documents", to="jobs.researchjob")),
            ],
        ),
        migrations.CreateModel(
            name="AgentEvent",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("agent_name", models.CharField(choices=[("planner", "Planner"), ("retriever", "Retriever"), ("analyst", "Analyst"), ("verifier", "Verifier"), ("hitl", "HITL")], max_length=20)),
                ("event_type", models.CharField(choices=[("started", "Started"), ("completed", "Completed"), ("interrupted", "Interrupted"), ("error", "Error")], max_length=20)),
                ("payload", models.JSONField(default=dict)),
                ("confidence", models.FloatField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("job", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="agent_events", to="jobs.researchjob")),
            ],
        ),
    ]
