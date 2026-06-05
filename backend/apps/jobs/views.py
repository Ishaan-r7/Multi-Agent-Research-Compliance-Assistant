from rest_framework import generics, status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import ResearchJob, UploadedDocument
from .serializers import ResearchJobSerializer, UploadedDocumentSerializer
from .tasks import ingest_document, run_agent_pipeline


class ResearchJobListCreateView(generics.ListCreateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = ResearchJobSerializer

    def get_queryset(self):
        return ResearchJob.objects.filter(user=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ResearchJobDetailView(generics.RetrieveDestroyAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = ResearchJobSerializer

    def get_queryset(self):
        return ResearchJob.objects.filter(user=self.request.user)


class DocumentUploadView(generics.CreateAPIView):
    permission_classes = (IsAuthenticated,)
    parser_classes = (MultiPartParser, FormParser)
    serializer_class = UploadedDocumentSerializer

    def create(self, request, *args, **kwargs):
        job = self._get_job()
        uploaded_file = request.FILES.get("file")
        if uploaded_file is None:
            raise ValidationError({"file": "This field is required."})

        document = UploadedDocument.objects.create(
            job=job,
            file=uploaded_file,
            filename=uploaded_file.name,
        )
        ingest_document.delay(str(document.id))

        serializer = self.get_serializer(document)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def _get_job(self):
        try:
            return ResearchJob.objects.get(id=self.kwargs["job_id"], user=self.request.user)
        except ResearchJob.DoesNotExist as exc:
            raise NotFound("Job not found.") from exc


class RunJobView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request, *args, **kwargs):
        job = self._get_job()
        if job.status != ResearchJob.Status.PENDING:
            raise ValidationError({"status": "Job must be pending to run."})

        job.status = ResearchJob.Status.RUNNING
        job.save(update_fields=["status"])
        run_agent_pipeline.delay(str(job.id))

        return Response({"status": "running", "job_id": str(job.id)}, status=status.HTTP_202_ACCEPTED)

    def _get_job(self):
        try:
            return ResearchJob.objects.get(id=self.kwargs["job_id"], user=self.request.user)
        except ResearchJob.DoesNotExist as exc:
            raise NotFound("Job not found.") from exc
