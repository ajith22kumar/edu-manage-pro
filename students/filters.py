import django_filters

from .models import Student


class StudentFilter(django_filters.FilterSet):
    admission_date_after = django_filters.DateFilter(field_name="admission_date", lookup_expr="gte")
    admission_date_before = django_filters.DateFilter(field_name="admission_date", lookup_expr="lte")
    min_age = django_filters.NumberFilter(method="filter_min_age")
    max_age = django_filters.NumberFilter(method="filter_max_age")

    class Meta:
        model = Student
        fields = ["school_class", "gender", "blood_group", "is_active"]

    def filter_min_age(self, queryset, name, value):
        from datetime import date
        cutoff = date.today().replace(year=date.today().year - int(value))
        return queryset.filter(date_of_birth__lte=cutoff)

    def filter_max_age(self, queryset, name, value):
        from datetime import date
        cutoff = date.today().replace(year=date.today().year - int(value))
        return queryset.filter(date_of_birth__gte=cutoff)
