from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter

from accounts.permissions import IsAdminOrSuperAdmin, ReadOnlyOrAdmin

from .models import SchoolClass, Subject
from .serializers import SchoolClassSerializer, SubjectSerializer


class SchoolClassViewSet(viewsets.ModelViewSet):
    queryset = SchoolClass.objects.select_related("class_teacher__user").all()
    serializer_class = SchoolClassSerializer
    permission_classes = [ReadOnlyOrAdmin]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["section"]
    search_fields = ["name", "section"]
    ordering_fields = ["name", "section", "capacity"]


class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [ReadOnlyOrAdmin]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["credits"]
    search_fields = ["name", "code"]
    ordering_fields = ["name", "credits"]
