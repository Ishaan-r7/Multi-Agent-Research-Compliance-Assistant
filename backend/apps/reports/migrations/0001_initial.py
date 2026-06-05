import uuid

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("jobs", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="ComplianceReport",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("executive_summary", models.TextField()),
                ("findings", models.JSONField()),
                ("recommendations", models.JSONField()),
                ("citations", models.JSONField()),
                ("confidence_score", models.FloatField()),
                ("hitl_interventions", models.IntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("job", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="report", to="jobs.researchjob")),
            ],
        ),
    ]
