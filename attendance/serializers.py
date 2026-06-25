from rest_framework import serializers

from .models import Attendance


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)

    class Meta:
        model = Attendance
        fields = ["id", "student", "student_name", "date", "status", "marked_by", "remarks", "created_at"]
        read_only_fields = ["id", "marked_by", "created_at"]


class BulkAttendanceItemSerializer(serializers.Serializer):
    student = serializers.UUIDField()
    status = serializers.ChoiceField(choices=Attendance.Status.choices)
    remarks = serializers.CharField(required=False, allow_blank=True, default="")


class BulkAttendanceSerializer(serializers.Serializer):
    """Lets a teacher submit a whole class's attendance for one date in a single call."""

    date = serializers.DateField()
    records = BulkAttendanceItemSerializer(many=True)
