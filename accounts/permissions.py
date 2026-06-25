"""
Reusable role-based permissions.

Every other app (students, teachers, academics, attendance, ...) imports
from here instead of redefining role checks — keeps RBAC consistent
across the whole project.
"""
from rest_framework.permissions import BasePermission

from .models import User


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.SUPER_ADMIN)


class IsAdminOrSuperAdmin(BasePermission):
    """Admin-level access: Admin and Super Admin both manage day-to-day records."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin_role)


class IsTeacher(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.TEACHER)


class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.STUDENT)


class IsParent(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == User.Role.PARENT)


class IsAdminOrTeacher(BasePermission):
    """Used by modules teachers can edit but only as far as their own classes (attendance, marks)."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_admin_role or request.user.role == User.Role.TEACHER)
        )


class ReadOnlyOrAdmin(BasePermission):
    """Safe methods open to any authenticated role; writes restricted to admins."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return request.user.is_admin_role
