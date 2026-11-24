from django.contrib import auth
from django.contrib.auth.models import User
from rest_framework import serializers

from generator_ts.models import Project, ProjectStage, StageTask, StagePicture


class ProjectsSerializer(serializers.ModelSerializer):

    class Meta:
        model = Project
        fields = '__all__'


class StagePictureSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagePicture
        fields = ["id", "stage", "image"]


class ProjectStageSerializer(serializers.ModelSerializer):
    pictures = StagePictureSerializer(many=True, read_only=True)

    class Meta:
        model = ProjectStage
        fields = '__all__'


class StageTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = StageTask
        fields = '__all__'


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'email')