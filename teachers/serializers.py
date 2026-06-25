from django.db import transaction
from rest_framework import serializers

from accounts.models import User
from accounts.serializers import UserSerializer

from .models import Teacher


class TeacherSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Teacher
        fields = [
            "id", "user", "employee_id", "qualification", "department",
            "experience_years", "salary", "joining_date", "photo", "is_active",
        ]


class TeacherCreateSerializer(serializers.ModelSerializer):
    """Admin-only: creates the User (role=TEACHER) and Teacher profile together."""

    username = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    first_name = serializers.CharField(write_only=True)
    last_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = Teacher
        fields = [
            "username", "email", "first_name", "last_name", "password",
            "employee_id", "qualification", "department", "experience_years",
            "salary", "joining_date", "photo",
        ]

    @transaction.atomic
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data.pop("username"),
            email=validated_data.pop("email"),
            first_name=validated_data.pop("first_name"),
            last_name=validated_data.pop("last_name", ""),
            password=validated_data.pop("password"),
            role=User.Role.TEACHER,
        )
        return Teacher.objects.create(user=user, **validated_data)
