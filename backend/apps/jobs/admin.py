from django.contrib import admin

from .models import AgentEvent, ResearchJob, UploadedDocument


@admin.register(ResearchJob)
class ResearchJobAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "user", "domain", "status", "created_at", "updated_at")
    list_filter = ("domain", "status", "created_at")
    search_fields = ("title", "query", "user__username")


@admin.register(UploadedDocument)
class UploadedDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "job", "filename", "embedded")
    list_filter = ("embedded",)
    search_fields = ("filename", "job__title")


@admin.register(AgentEvent)
class AgentEventAdmin(admin.ModelAdmin):
    list_display = ("id", "job", "agent_name", "event_type", "confidence", "created_at")
    list_filter = ("agent_name", "event_type", "created_at")
    search_fields = ("job__title",)
