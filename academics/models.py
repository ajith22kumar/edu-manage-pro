import uuid

from django.conf import settings
from django.db import models


class SchoolClass(models.Model):
    """E.g. 'Grade 10 - Section A'. Capacity-managed, with one homeroom teacher."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    section = models.CharField(max_length=10, blank=True)
    capacity = models.PositiveIntegerField(default=40)
    class_teacher = models.ForeignKey(
        "teachers.Teacher", on_delete=models.SET_NULL, null=True, blank=True, related_name="homeroom_classes"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "school_classes"
        unique_together = ("name", "section")
        ordering = ["name", "section"]

    def __str__(self):
        return f"{self.name} - {self.section}" if self.section else self.name

    @property
    def current_strength(self):
        return self.students.count()

    @property
    def seats_available(self):
        return max(self.capacity - self.current_strength, 0)


class Subject(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    credits = models.PositiveSmallIntegerField(default=1)
    school_classes = models.ManyToManyField(SchoolClass, related_name="subjects", blank=True)
    teachers = models.ManyToManyField("teachers.Teacher", related_name="subjects_taught", blank=True)

    class Meta:
        db_table = "subjects"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"
