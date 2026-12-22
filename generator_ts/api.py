import time
from typing import Any

import pyotp
from django.core.files.base import ContentFile
from django.db.models import Avg, Count, Max, Min, Q, Sum
from django.contrib.auth import login as django_login
from django.contrib.auth import logout as django_logout
from django.contrib.auth import authenticate
from django.utils import timezone

from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, ReadOnlyModelViewSet
from rest_framework import mixins, serializers, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny

from generator_ts.filters import ProjectFilter
from generator_ts.pagination import DefaultPagination
from generator_ts.models import *
from generator_ts.serializers import ProjectsSerializer, ProjectStageSerializer, StageTaskSerializer, \
    TechnicalSpecificationSerializer, UserSerializer, \
    StagePictureSerializer, GenerateTSSerializer
from generator_ts.services.generator_technical_specification import generate_ts
from generator_ts.permissions import TotpRequired


class ProjectsViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Project.objects.select_related(
        "manager", "manager__profile",
        "customer", "customer__profile"
    ).all().order_by('-id')
    serializer_class = ProjectsSerializer
    pagination_class = DefaultPagination
    filterset_class = ProjectFilter

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()

        if user.is_superuser:
            return qs

        user_roles = set(user.profile.roles.values_list('id', flat=True))

        if not user_roles or user_roles == {Role.Choices.UNDEFINED}:
            return qs.none()

        query = Q()

        if Role.Choices.MANAGER in user_roles:
            query |= Q(manager=user)

        if Role.Choices.CUSTOMER in user_roles:
            query |= Q(customer=user)

        if Role.Choices.EXECUTOR in user_roles:
            query |= Q(projectstage__stagetask__executor=user)

        return qs.filter(query).distinct()

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        active = serializers.IntegerField()
        earliest_start = serializers.DateField(allow_null=True)
        latest_end = serializers.DateField(allow_null=True)
        total_budget = serializers.DecimalField(max_digits=18, decimal_places=2, allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())
        today = timezone.localdate()

        stats = qs.aggregate(
            count=Count("id", distinct=True),
            active=Count("id", filter=Q(dend__gte=today), distinct=True),
        )
        budget = StageTask.objects.filter(stage__project__in=qs).aggregate(
            total_budget=Sum("cost"),
        )
        stats.update(budget)

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    @action(detail=False, url_path='stages', methods=['GET'])
    def stages(self, request):
        project_id = request.query_params.get('project')
        executor_id = request.query_params.get('executor')

        qs = ProjectStage.objects.filter(project_id=project_id)

        if executor_id:
            qs = qs.filter(stagetask__executor_id=executor_id)

        qs = qs.distinct().order_by('stage_number')

        data = [{"id": s.id,
                 "stage_number": s.stage_number,
                 "title": s.title,
                 }
                for s in qs
                ]
        return Response(data)

    @action(detail=False, url_path='executors', methods=['GET'])
    def executors(self, request):
        project_id = request.query_params.get('project')
        qs = (
            User.objects
            .filter(stagetask__isnull=False)
            .select_related("profile")
            .prefetch_related("profile__roles")
        )
        if project_id:
            qs = qs.filter(stagetask__stage__project=project_id)

        users = UserSerializer(qs.distinct(), many=True).data
        return Response(users)

    @action(detail=False, url_path='generate-ts', methods=['POST'], permission_classes=[TotpRequired])
    def generate_ts(self, request):
        project = Project.objects.get(pk=request.data.get('project'))
        serializer = GenerateTSSerializer(
            data=request.data,
            context={'project': project}
        )

        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        buffer = generate_ts(
            project=project,
            executor_id=data['executor_id'],
            paid_stage_ids=data['paid_stage_ids'],
            contract_number=data['contract_number'],
            customer_position=data.get('customer_position', ''),
            manager_position=data.get('manager_position', ''),
        )

        executor = User.objects.get(pk=data["executor_id"])
        stamp = timezone.localtime().strftime("%Y-%m-%d_%H-%M")
        filename = f"Ts_{project.id}_{executor.username}_{stamp}.docx"

        ts_doc = TechnicalSpecification.objects.create(
            project=project,
            executor=executor,
            contract_number=data["contract_number"],
            customer_position=data.get("customer_position", ""),
            manager_position=data.get("manager_position", ""),
        )

        ts_doc.stages.set(data["paid_stage_ids"])
        ts_doc.file.save(filename, ContentFile(buffer.getvalue()), save=True)

        return Response(TechnicalSpecificationSerializer(ts_doc, context={"request": request}).data)


class TechnicalSpecificationViewSet(
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = (
        TechnicalSpecification.objects
        .select_related("executor", "executor__profile")
        .prefetch_related("stages")
        .all()
    )
    serializer_class = TechnicalSpecificationSerializer
    permission_classes = [TotpRequired]
    filterset_fields = {"project": ["exact"]}


class ProjectStageViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = (
        ProjectStage.objects
        .select_related("project")
        .prefetch_related("pictures")
        .order_by("stage_number")
    )
    serializer_class = ProjectStageSerializer
    pagination_class = DefaultPagination
    filterset_fields = {
        "project": ["exact"],
        "stage_number": ["exact"],
        "title": ["icontains"],
        "executor_deadline": ["gte", "lte"],
        "customer_deadline": ["gte", "lte"],
    }

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        nearest_deadline = serializers.DateField(allow_null=True)
        latest_deadline = serializers.DateField(allow_null=True)
        total_cost = serializers.DecimalField(max_digits=18, decimal_places=2, allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())

        stats = qs.aggregate(
            count=Count("*"),
            nearest_deadline=Min("executor_deadline"),
            latest_deadline=Max("customer_deadline"),
        )
        cost = StageTask.objects.filter(stage__in=qs).aggregate(
            total_cost=Sum("cost"),
        )

        stats.update(cost)

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    @action(detail=False, url_path='next-number', methods=['GET'])
    def next_number(self, request):
        project_id = request.query_params.get('project')
        max_num = (
            ProjectStage.objects.filter(project_id=project_id)
            .aggregate(max_num=Max('stage_number'))['max_num']
        )
        return Response({'next_number': (max_num or 0) + 1})


class StagePictureViewSet(
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = StagePicture.objects.all()
    serializer_class = StagePictureSerializer
    permission_classes = [TotpRequired]


class StageTaskViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = (
        StageTask.objects
        .select_related("executor", "executor__profile")
        .order_by("task_number")
    )
    serializer_class = StageTaskSerializer
    pagination_class = DefaultPagination
    filterset_fields = {
        'stage': ['exact'],
        'task_number': ['exact'],
        'description': ['icontains'],
        'executor': ['exact'],
        'cost': ['gte', 'lte'],
    }

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        executors_count = serializers.IntegerField()
        total_cost = serializers.DecimalField(max_digits=18, decimal_places=2, allow_null=True)
        avg_cost = serializers.DecimalField(max_digits=18, decimal_places=2, allow_null=True)
        min_cost = serializers.DecimalField(max_digits=18, decimal_places=2, allow_null=True)
        max_cost = serializers.DecimalField(max_digits=18, decimal_places=2, allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())

        stats = qs.aggregate(
            count=Count("*"),
            executors_count=Count("executor", distinct=True),
            total_cost=Sum("cost"),
            avg_cost=Avg("cost"),
            min_cost=Min("cost"),
            max_cost=Max("cost"),
        )

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    @action(detail=False, url_path='executors', methods=['GET'])
    def executors(self, request):
        stage_id = request.query_params.get('stage')
        qs = (
            User.objects
            .filter(stagetask__isnull=False)
            .select_related("profile")
            .prefetch_related("profile__roles")
        )
        if stage_id:
            qs = qs.filter(stagetask__stage_id=stage_id)

        users = UserSerializer(qs.distinct(), many=True).data
        return Response(users)

    @action(detail=False, url_path='next-number', methods=['GET'])
    def next_number(self, request):
        stage_id = request.query_params.get('stage')
        max_num = (
            StageTask.objects.filter(stage_id=stage_id)
            .aggregate(max_num=Max('task_number'))['max_num']
        )
        return Response({'next_number': (max_num or 0) + 1})


class UserViewSet(ReadOnlyModelViewSet):
    queryset = (
        User.objects.select_related("profile").all()
    )
    serializer_class = UserSerializer


class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path="refresh-totp", methods=['POST'])
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        url = k.provisioning_uri(self.request.user.username, issuer_name="Система управления проектами")
        return Response({
            'url': url
        })

    @action(detail=False, url_path="validate-totp", methods=['POST'])
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()

        serializer = InnerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        totp_key = request.user.profile.totp_key
        if not totp_key:
            return Response(
                {"status": "restricted", "detail": "Сначала сгенерируйте QR-код на вкладке «Настройка 2FA»."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        k = pyotp.totp.TOTP(totp_key)

        if k.verify(serializer.validated_data["key"]):
            request.session["totp_activated"] = True
            request.session["totp_timeout"] = time.time() + 5 * 60
            return Response({"status": "ok"})

        request.session["totp_activated"] = False
        return Response({"status": "restricted"}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, url_path='me', methods=['GET'], permission_classes=[AllowAny])
    def get_me(self, request, *args, **kwargs):
        data: dict[str, Any] = {
            'is_authenticated': self.request.user.is_authenticated
        }

        if self.request.user.is_authenticated:
            totp_activated = request.session.get("totp_activated", False)
            totp_timeout = request.session.get("totp_timeout", 0)

            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "roles": list(self.request.user.profile.roles.values_list("name", flat=True)),
                "totp_active": bool(totp_activated and time.time() < totp_timeout),
            })

        return Response(data=data)

    @action(detail=False, url_path='logout', methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)

        return Response()

    @action(detail=False, url_path="login", methods=['POST'], permission_classes=[AllowAny])
    def login(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            'success': success
        }, status=status_code)
