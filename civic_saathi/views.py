from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Complaint, ComplaintLog
from .serializers import (
    ComplaintCreateSerializer,
    ComplaintLogSerializer,
    ComplaintSerializer,
)


# ---------------------------
# User creates a complaint
# POST /api/complaints/create/
# ---------------------------
class ComplaintCreateView(generics.CreateAPIView):
    serializer_class = ComplaintCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ---------------------------
# User sees ALL his complaints
# GET /api/complaints/my/
# ---------------------------
class MyComplaintsView(generics.ListAPIView):
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Complaint.objects.filter(user=self.request.user).order_by("-created_at")


# ---------------------------
# Complaint detail + progress
# GET /api/complaints/<id>/
# ---------------------------
class ComplaintDetailView(generics.RetrieveAPIView):
    queryset = Complaint.objects.all()
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]


# ---------------------------
# Logs for tracking progress
# GET /api/complaints/<id>/logs/
# ---------------------------
class ComplaintLogsView(generics.ListAPIView):
    serializer_class = ComplaintLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ComplaintLog.objects.filter(
            complaint_id=self.kwargs["pk"]
        ).order_by("-timestamp")


# ---------------------------
# User logout
# POST /api/logout/
# ---------------------------
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout(request):
    """User logout"""
    if hasattr(request.user, "auth_token"):
        request.user.auth_token.delete()
    return Response({"message": "Successfully logged out"}, status=status.HTTP_200_OK)


# ---------------------------
# Worker logout
# POST /api/worker/logout/
# ---------------------------
@api_view(["POST"])
@permission_classes([AllowAny])
def worker_logout(request):
    """Worker logout"""
    if hasattr(request, "auth") and hasattr(request.auth, "delete"):
        request.auth.delete()
    elif (
        hasattr(request.user, "is_authenticated")
        and request.user.is_authenticated
        and hasattr(request.user, "auth_token")
    ):
        request.user.auth_token.delete()
    return Response({"message": "Worker logged out successfully"}, status=status.HTTP_200_OK)