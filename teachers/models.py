import uuid

from django.conf import settings
from django.db import models


class Teacher(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="teacher_profile")
    employee_id = models.CharField(max_length=30, unique=True)
    qualification = models.CharField(max_length=150, blank=True)
    department = models.CharField(max_length=100, blank=True)
    experience_years = models.PositiveSmallIntegerField(default=0)
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    joining_date = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to="teachers/photos/", null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "teachers"
        indexes = [models.Index(fields=["employee_id"]), models.Index(fields=["department"])]

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.employee_id})"
