import django_filters
from django.db.models import Q
from generator_ts.models import Project


class ProjectFilter(django_filters.FilterSet):
    person = django_filters.CharFilter(method="filter_person")

    class Meta:
        model = Project
        fields = {
            "title": ["icontains"],
            "dbeg": ["gte"],
            "dend": ["lte"],
        }

    def filter_person(self, queryset, name, value):
        if not value:
            return queryset

        return queryset.filter(
            Q(manager__profile__fio__icontains=value)
            | Q(customer__profile__fio__icontains=value)
            | Q(projectstage__stagetask__executor__profile__fio__icontains=value)
        ).distinct()
