from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "email", "role", "first_name", "last_name", "is_active", "created_at")
    list_filter = ("role", "is_active", "is_email_verified")
    search_fields = ("username", "email", "first_name", "last_name")
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("EduManage Pro", {"fields": ("role", "phone", "is_email_verified")}),
    )
