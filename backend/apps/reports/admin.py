from django.contrib import admin

from .models import ComplianceReport


@admin.register(ComplianceReport)
class ComplianceReportAdmin(admin.ModelAdmin):
    list_display = ("id", "job", "confidence_score", "hitl_interventions", "created_at")
    list_filter = ("created_at",)
    search_fields = ("job__title",)
