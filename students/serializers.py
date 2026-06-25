from django.conf import settings
from django.db import transaction
from django.utils.crypto import get_random_string
from rest_framework import serializers

from accounts.models import User

from .models import Student


class StudentSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    school_class_name = serializers.CharField(source="school_class.name", read_only=True, default=None)

    class Meta:
        model = Student
        fields = [
            "id", "student_id", "roll_number", "first_name", "last_name", "full_name",
            "date_of_birth", "gender", "email", "phone", "address",
            "parent_name", "parent_phone", "parent_email", "parent",
            "school_class", "school_class_name", "admission_date", "blood_group",
            "photo", "is_active", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_roll_number(self, value):
        if not value.strip():
            raise serializers.ValidationError("Roll number cannot be blank.")
        return value


class StudentCreateSerializer(StudentSerializer):
    """
    Optionally creates a linked login (User, role=STUDENT) at the same time
    the admin creates the student record, using the student's own email.
    Pass `create_login=true` to opt in; defaults to False (record-only,
    matching how most schools onboard students before issuing credentials).
    """

    create_login = serializers.BooleanField(write_only=True, required=False, default=False)
    initial_password = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta(StudentSerializer.Meta):
        fields = StudentSerializer.Meta.fields + ["create_login", "initial_password"]

    @transaction.atomic
    def create(self, validated_data):
        create_login = validated_data.pop("create_login", False)
        initial_password = validated_data.pop("initial_password", "") or get_random_string(12)

        student = Student.objects.create(**validated_data)

        if create_login:
            username = student.student_id.lower()
            user = User.objects.create_user(
                username=username,
                email=student.email,
                first_name=student.first_name,
                last_name=student.last_name,
                password=initial_password,
                role=User.Role.STUDENT,
            )
            student.user = user
            student.save(update_fields=["user"])

        return student
