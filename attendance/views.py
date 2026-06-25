from django.db import transaction
from django.db.models import Count, Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.permissions import IsAdminOrTeacher

from .models import Attendance
from .serializers import AttendanceSerializer, BulkAttendanceSerializer


class AttendanceViewSet(viewsets.ModelViewSet):
    """
    Admin and Teacher can mark/view attendance. Students/parents read their
    own records through the student/parent-facing summary endpoints (see
    students.views.StudentViewSet.me, my_children — attendance is surfaced
    there via the report action below).
    """

    queryset = Attendance.objects.select_related("student").all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAdminOrTeacher]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["student", "date", "status"]

    def perform_create(self, serializer):
        serializer.save(marked_by=self.request.user)

    @action(detail=False, methods=["post"], url_path="bulk-mark")
    @transaction.atomic
    def bulk_mark(self, request):
        """POST /api/attendance/bulk-mark/ — mark a whole class in one request."""
        serializer = BulkAttendanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        date = serializer.validated_data["date"]
        created, updated = 0, 0
        for record in serializer.validated_data["records"]:
            obj, was_created = Attendance.objects.update_or_create(
                student_id=record["student"],
                date=date,
                defaults={
                    "status": record["status"],
                    "remarks": record.get("remarks", ""),
                    "marked_by": request.user,
                },
            )
            created += 1 if was_created else 0
            updated += 0 if was_created else 1
        return Response({"created": created, "updated": updated}, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="report/(?P<student_id>[^/.]+)")
    def report(self, request, student_id=None):
        """GET /api/attendance/report/<student_id>/ — attendance % breakdown."""
        qs = Attendance.objects.filter(student_id=student_id)
        total = qs.count()
        if total == 0:
            return Response({"total": 0, "present_percentage": 0, "breakdown": {}})
        breakdown = qs.values("status").annotate(count=Count("id"))
        breakdown_map = {row["status"]: row["count"] for row in breakdown}
        present = breakdown_map.get(Attendance.Status.PRESENT, 0) + breakdown_map.get(Attendance.Status.LATE, 0)
        return Response({
            "total": total,
            "present_percentage": round(present / total * 100, 2),
            "breakdown": breakdown_map,
        })
