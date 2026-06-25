from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsAdminOrSuperAdmin

from .models import Teacher
from .serializers import TeacherCreateSerializer, TeacherSerializer


class TeacherViewSet(viewsets.ModelViewSet):
    """
    Full CRUD restricted to Admin/Super Admin.
    GET /api/teachers/me/ lets a logged-in teacher fetch their own profile.
    """

    queryset = Teacher.objects.select_related("user").all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["department", "is_active"]
    search_fields = ["employee_id", "user__first_name", "user__last_name", "user__email"]
    ordering_fields = ["employee_id", "experience_years", "joining_date"]

    def get_serializer_class(self):
        if self.action == "create":
            return TeacherCreateSerializer
        return TeacherSerializer

    def get_permissions(self):
        if self.action == "me":
            return [IsAuthenticated()]
        return [IsAdminOrSuperAdmin()]

    @action(detail=False, methods=["get"])
    def me(self, request):
        teacher = getattr(request.user, "teacher_profile", None)
        if teacher is None:
            return Response({"detail": "No teacher profile for this account."}, status=404)
        return Response(TeacherSerializer(teacher).data)
