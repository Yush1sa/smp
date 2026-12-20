from django.contrib.auth.models import User
from rest_framework import serializers

from generator_ts.models import Project, ProjectStage, StageTask, StagePicture, TechnicalSpecification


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
    executor_name = serializers.CharField(source="executor.profile.short_fio", read_only=True)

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


class GenerateTSSerializer(serializers.Serializer):
    executor_id = serializers.IntegerField()
    paid_stage_ids = serializers.ListField(
        child=serializers.IntegerField(), allow_empty=False
    )
    contract_number = serializers.CharField(required=False, allow_blank=True, default="")
    customer_position = serializers.CharField(required=False, allow_blank=True, default="")
    manager_position = serializers.CharField(required=False, allow_blank=True, default="")

    def validate_executor_id(self, value):
        project = self.context['project']
        exists = StageTask.objects.filter(stage__project=project, executor_id=value).exists()
        if not exists:
            raise serializers.ValidationError("Executor does not exist in project")
        return value

    def validate_paid_stage_ids(self, value):
        project = self.context['project']
        valid = set(
            ProjectStage.objects.filter(project=project, id__in=value)
            .values_list('id', flat=True)
        )
        missing = set(value) - valid
        if missing:
            raise serializers.ValidationError(f"Stages not in project: {sorted(missing)}")
        return value


class TechnicalSpecificationSerializer(serializers.ModelSerializer):
    executor_name = serializers.CharField(source="executor.profile.short_fio", read_only=True)
    stage_numbers = serializers.SerializerMethodField()

    class Meta:
        model = TechnicalSpecification
        fields = [
            "id",
            "project",
            "executor",
            "executor_name",
            "stage_numbers",
            "contract_number",
            "customer_position",
            "manager_position",
            "file",
            "created_at",
        ]

    def get_stage_numbers(self, obj):
        return list(obj.stages.values_list("stage_number", flat=True))

