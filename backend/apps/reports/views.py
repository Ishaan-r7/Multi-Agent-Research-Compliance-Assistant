from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import RetrieveAPIView
import weasyprint

from apps.jobs.models import ResearchJob

from .models import ComplianceReport
from .serializers import ComplianceReportSerializer


def _get_report_for_user(job_id, user):
    job = get_object_or_404(ResearchJob, id=job_id)
    if not (job.user == user or user.role in ("reviewer", "admin")):
        return None, Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
    try:
        report = ComplianceReport.objects.select_related("job").get(job=job)
    except ComplianceReport.DoesNotExist:
        return None, Response({"detail": "Report not ready yet."}, status=status.HTTP_404_NOT_FOUND)
    return report, None


class ReportDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, job_id):
        report, err = _get_report_for_user(job_id, request.user)
        if err:
            return err
        return Response(ComplianceReportSerializer(report).data)


class ReportExportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, job_id):
        report, err = _get_report_for_user(job_id, request.user)
        if err:
            return err
        html = render_to_string("reports/report_pdf.html", {"report": report})
        pdf = weasyprint.HTML(string=html).write_pdf()
        response = HttpResponse(pdf, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="report-{job_id}.pdf"'
        return response
