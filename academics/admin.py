from django.contrib import admin

from .models import SchoolClass, Subject


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ("name", "section", "capacity", "current_strength", "class_teacher")
    search_fields = ("name", "section")


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "credits")
    search_fields = ("name", "code")
    filter_horizontal = ("school_classes", "teachers")
