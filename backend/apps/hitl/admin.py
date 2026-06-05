from django.contrib import admin

from .models import HITLReview


@admin.register(HITLReview)
class HITLReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "job", "triggered_by", "reviewer", "decision", "created_at", "resolved_at")
    list_filter = ("decision", "triggered_by", "created_at")
    search_fields = ("job__title", "reviewer__username")
