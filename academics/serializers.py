from rest_framework import serializers

from .models import SchoolClass, Subject


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ["id", "name", "code", "credits", "school_classes", "teachers"]


class SchoolClassSerializer(serializers.ModelSerializer):
    current_strength = serializers.ReadOnlyField()
    seats_available = serializers.ReadOnlyField()
    class_teacher_name = serializers.CharField(source="class_teacher.user.get_full_name", read_only=True, default=None)

    class Meta:
        model = SchoolClass
        fields = [
            "id", "name", "section", "capacity", "class_teacher", "class_teacher_name",
            "current_strength", "seats_available", "created_at",
        ]

    def validate(self, attrs):
        capacity = attrs.get("capacity", getattr(self.instance, "capacity", None))
        if capacity is not None and capacity < 1:
            raise serializers.ValidationError({"capacity": "Capacity must be at least 1."})
        return attrs
