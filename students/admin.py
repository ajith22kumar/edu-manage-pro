from django.contrib import admin

from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id", "roll_number", "first_name", "last_name", "school_class", "is_active")
    search_fields = ("student_id", "roll_number", "first_name", "last_name", "email")
    list_filter = ("school_class", "gender", "is_active", "blood_group")
