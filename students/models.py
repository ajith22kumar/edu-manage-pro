import uuid

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models


phone_validator = RegexValidator(r"^\+?\d{7,15}$", "Enter a valid phone number.")


class Student(models.Model):
    class Gender(models.TextChoices):
        MALE = "MALE", "Male"
        FEMALE = "FEMALE", "Female"
        OTHER = "OTHER", "Other"

    class BloodGroup(models.TextChoices):
        A_POS = "A+", "A+"
        A_NEG = "A-", "A-"
        B_POS = "B+", "B+"
        B_NEG = "B-", "B-"
        AB_POS = "AB+", "AB+"
        AB_NEG = "AB-", "AB-"
        O_POS = "O+", "O+"
        O_NEG = "O-", "O-"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile", null=True, blank=True
    )

    student_id = models.CharField(max_length=30, unique=True)
    roll_number = models.CharField(max_length=20)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=Gender.choices)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, validators=[phone_validator], blank=True)
    address = models.TextField(blank=True)

    parent_name = models.CharField(max_length=150, blank=True)
    parent_phone = models.CharField(max_length=20, validators=[phone_validator], blank=True)
    parent_email = models.EmailField(blank=True)
    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="children", limit_choices_to={"role": "PARENT"},
    )

    school_class = models.ForeignKey(
        "academics.SchoolClass", on_delete=models.SET_NULL, null=True, blank=True, related_name="students"
    )

    admission_date = models.DateField()
    blood_group = models.CharField(max_length=5, choices=BloodGroup.choices, blank=True)
    photo = models.ImageField(upload_to="students/photos/", null=True, blank=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "students"
        unique_together = ("school_class", "roll_number")
        ordering = ["school_class", "roll_number"]
        indexes = [
            models.Index(fields=["student_id"]),
            models.Index(fields=["last_name", "first_name"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.student_id})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
