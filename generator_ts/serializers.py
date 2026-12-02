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
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "full_name"]

    def get_full_name(self, obj):
        profile = getattr(obj, "profile", None)
        return profile.short_fio if profile else obj.username