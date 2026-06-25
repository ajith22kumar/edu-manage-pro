import csv

from django.http import HttpResponse
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.models import User
from accounts.permissions import IsAdminOrSuperAdmin, IsAdminOrTeacher

from .filters import StudentFilter
from .models import Student
from .serializers import StudentCreateSerializer, StudentSerializer


class StudentViewSet(viewsets.ModelViewSet):
    """
    Admin/Super Admin: full CRUD.
    Teacher: read-only (needed for attendance/marks entry context).
    Student: can only see their own record via /me/.
    Parent: can only see their children via /my-children/.
    """

    queryset = Student.objects.select_related("school_class", "parent").all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = StudentFilter
    search_fields = ["student_id", "roll_number", "first_name", "last_name", "email", "parent_name"]
    ordering_fields = ["roll_number", "first_name", "last_name", "admission_date", "created_at"]

    def get_serializer_class(self):
        if self.action == "create":
            return StudentCreateSerializer
        return StudentSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAdminOrTeacher()]
        if self.action in ("me", "my_children"):
            return [IsAuthenticated()]
        return [IsAdminOrSuperAdmin()]

    @action(detail=False, methods=["get"])
    def me(self, request):
        student = getattr(request.user, "student_profile", None)
        if student is None:
            return Response({"detail": "No student profile for this account."}, status=404)
        return Response(StudentSerializer(student).data)

    @action(detail=False, methods=["get"], url_path="my-children")
    def my_children(self, request):
        if request.user.role != User.Role.PARENT:
            return Response({"detail": "Only parent accounts can use this endpoint."}, status=403)
        children = Student.objects.filter(parent=request.user)
        return Response(StudentSerializer(children, many=True).data)

    @action(detail=False, methods=["get"], permission_classes=[IsAdminOrSuperAdmin])
    def export(self, request):
        """GET /api/students/export/?format=csv — streams the filtered queryset as CSV."""
        queryset = self.filter_queryset(self.get_queryset())
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="students_export.csv"'
        writer = csv.writer(response)
        writer.writerow([
            "Student ID", "Roll No", "First Name", "Last Name", "Email", "Phone",
            "Class", "Gender", "DOB", "Admission Date", "Blood Group", "Active",
        ])
        for s in queryset:
            writer.writerow([
                s.student_id, s.roll_number, s.first_name, s.last_name, s.email, s.phone,
                s.school_class.name if s.school_class else "", s.gender, s.date_of_birth,
                s.admission_date, s.blood_group, s.is_active,
            ])
        return response
