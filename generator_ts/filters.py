import django_filters
from django.db.models import Q
from generator_ts.models import Project

class ProjectFilter(django_filters.FilterSet):
    person = django_filters.NumberFilter(method="filter_person")

    class Meta:
        model = Project
        fields = {
            "title": ["icontains"],
            "dbeg": ["gte"],
            "dend": ["lte"],
        }

    def filter_person(self, queryset, name, value):
        return queryset.filter(
            Q(manager_id=value) | Q(customer_id=value) | Q(projectstage__stagetask__executor_id=value)
        ).distinct()