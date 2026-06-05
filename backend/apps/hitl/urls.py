from django.urls import path

from .views import HITLResolveView, HITLReviewDetailView, HITLReviewListView


urlpatterns = [
    path("hitl/reviews/", HITLReviewListView.as_view(), name="hitl-review-list"),
    path("hitl/reviews/<uuid:pk>/", HITLReviewDetailView.as_view(), name="hitl-review-detail"),
    path("hitl/reviews/<uuid:pk>/resolve/", HITLResolveView.as_view(), name="hitl-review-resolve"),
]
