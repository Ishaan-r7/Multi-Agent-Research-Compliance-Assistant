from django.utils import timezone
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import HITLReview
from .serializers import HITLReviewSerializer


class HITLReviewListView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = HITLReviewSerializer

    def get_queryset(self):
        queryset = HITLReview.objects.filter(decision=HITLReview.Decision.PENDING)
        if self.request.user.role in {"reviewer", "admin"}:
            return queryset.order_by("-created_at")
        return queryset.filter(job__user=self.request.user).order_by("-created_at")


class HITLReviewDetailView(generics.RetrieveAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = HITLReviewSerializer

    def get_queryset(self):
        queryset = HITLReview.objects.all()
        if self.request.user.role in {"reviewer", "admin"}:
            return queryset
        return queryset.filter(job__user=self.request.user)


class HITLResolveView(generics.UpdateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = HITLReviewSerializer
    http_method_names = ["post"]

    def get_queryset(self):
        return HITLReview.objects.all()

    def post(self, request, *args, **kwargs):
        if request.user.role not in {"reviewer", "admin"}:
            raise PermissionDenied("Only reviewers and admins can resolve HITL reviews.")

        review = self.get_object()
        if review.decision != HITLReview.Decision.PENDING:
            raise ValidationError({"decision": "Review is already resolved."})

        decision = request.data.get("decision")
        if decision not in {
            HITLReview.Decision.APPROVED,
            HITLReview.Decision.REJECTED,
            HITLReview.Decision.MODIFIED,
        }:
            raise ValidationError({"decision": "Decision must be approved, rejected, or modified."})

        review.decision = decision
        review.reviewer = request.user
        review.reviewer_note = request.data.get("note", "")
        review.resolved_at = timezone.now()
        if decision == HITLReview.Decision.MODIFIED:
            modified_output = request.data.get("modified_output")
            if not modified_output:
                raise ValidationError({"modified_output": "This field is required when decision is modified."})
            review.modified_output = {"text": modified_output}

        review.save(
            update_fields=[
                "decision",
                "reviewer",
                "reviewer_note",
                "resolved_at",
                "modified_output",
            ]
        )
        return Response(self.get_serializer(review).data)
