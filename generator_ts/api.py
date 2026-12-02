from typing import Any

from django.db.models import Q
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, ReadOnlyModelViewSet
from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from generator_ts.pagination import DefaultPagination

from django.contrib.auth import login as django_login
from django.contrib.auth import logout as django_logout
from django.contrib.auth import authenticate

from generator_ts.models import *
from generator_ts.serializers import ProjectsSerializer, ProjectStageSerializer, StageTaskSerializer, UserSerializer, \
    StagePictureSerializer


class ProjectsViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Project.objects.all()
    serializer_class = ProjectsSerializer
    pagination_class = DefaultPagination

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


class ProjectStageViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = ProjectStage.objects.all().order_by('stage_number')
    serializer_class = ProjectStageSerializer
    pagination_class = DefaultPagination
    filterset_fields = ['project']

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

class StageTaskViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = StageTask.objects.all().order_by('task_number')
    serializer_class = StageTaskSerializer
    pagination_class = DefaultPagination
    filterset_fields = ['stage']



class UserViewSet(ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path='me', methods=['GET'], permission_classes=[AllowAny])
    def get_me(self, request, *args, **kwargs):
        data : dict[str, Any] = {
            'is_authenticated': self.request.user.is_authenticated
        }

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "roles": list(self.request.user.profile.roles.values_list('name', flat=True))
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