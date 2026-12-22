from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver


class Role(models.Model):
    class Choices(models.IntegerChoices):
        UNDEFINED = 0, "Не определено"
        CUSTOMER = 1, "Заказчик"
        MANAGER = 2, "Менеджер"
        EXECUTOR = 3, "Исполнитель"

    id = models.IntegerField(primary_key=True, choices=Choices)
    name = models.CharField(max_length=50, editable=False)

    def __str__(self):
        return self.name


class Profile(models.Model):
    user = models.OneToOneField("auth.User", on_delete=models.CASCADE, null=True, blank=True)
    fio = models.CharField("ФИО", max_length=255, blank=True, default="")
    roles = models.ManyToManyField(Role, blank=True, verbose_name="Роли")
    totp_key = models.TextField("TOTP ключа", null=True, blank=True)

    @property
    def short_fio(self) -> str:
        raw = self.fio.strip()
        if not raw:
            return self.user.username if self.user else ""

        parts = raw.split()
        if len(parts) == 1:
            return parts[0]

        initials = "".join(f"{p[0]}." for p in parts[1:3])
        return f"{initials} {parts[0]}"

    def __str__(self):
        return self.short_fio or f"Profile {self.id}"


@receiver(post_save, sender=User)
def on_user_create(sender, instance, created, *args, **kwargs):
    if created:
        profile = Profile.objects.create(user=instance)

        undefined_role, _ = Role.objects.get_or_create(
            id=Role.Choices.UNDEFINED
        )

        profile.roles.add(undefined_role)


class Project(models.Model):
    title = models.TextField("Название проекта")
    dbeg = models.DateField("Дата начала проекта")
    dend = models.DateField("Дата конца проекта")
    manager = models.ForeignKey("auth.User", on_delete=models.CASCADE, null=True, related_name="manager_marks")
    customer = models.ForeignKey("auth.User", on_delete=models.CASCADE, null=True, related_name="customer_marks")
    structure_code = models.IntegerField("Код структуры")
    kosgu = models.IntegerField("КОСГУ")
    kps = models.IntegerField("КПС")
    summ_application = models.IntegerField("Сводная заявка")
    funding_article = models.TextField("Статья финансирования")
    reflect_method = models.TextField("Способ отражения")
    picture = models.ImageField("Изображение", null=True, upload_to="projects")

    def __str__(self):
        return self.title


@receiver(post_save, sender=Project)
def assign_project_roles(sender, instance, *args, **kwargs):
    if instance.manager:
        assign_role(instance.manager, Role.Choices.MANAGER)

    if instance.customer:
        assign_role(instance.customer, Role.Choices.CUSTOMER)


class ProjectStage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    stage_number = models.SmallIntegerField("Номер этапа")
    title = models.TextField("Название этапа")
    executor_deadline = models.DateField("Срок выполнения этапа")
    customer_deadline = models.DateField("Срок приёмки результата")
    result = models.TextField("Результат этапа")
    material_result = models.TextField("Материальные носители этапа")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project", "stage_number"],
                name="unique_stage_number",
            )
        ]

    def __str__(self):
        return self.title


class StagePicture(models.Model):
    stage = models.ForeignKey(ProjectStage, on_delete=models.CASCADE, related_name="pictures")
    image = models.ImageField("Изображение", upload_to="stages")


class StageTask(models.Model):
    stage = models.ForeignKey(ProjectStage, on_delete=models.CASCADE)
    task_number = models.SmallIntegerField("Номер задачи")
    executor = models.ForeignKey("auth.User", on_delete=models.CASCADE, null=True, blank=True)
    cost = models.DecimalField(max_digits=15, decimal_places=2)
    description = models.TextField("Содержание задачи")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["stage", "task_number"],
                name="unique_task_number",
            )
        ]


@receiver(post_save, sender=StageTask)
def assign_project_roles(sender, instance, *args, **kwargs):
    if instance.executor:
        assign_role(instance.executor, Role.Choices.EXECUTOR)


def assign_role(user, role_id):
    if not user:
        return

    profile, _ = Profile.objects.get_or_create(user=user)

    role, _ = Role.objects.get_or_create(id=role_id)

    profile.roles.add(role)

    undefined_role = Role.objects.filter(
        id=Role.Choices.UNDEFINED
    ).first()

    if undefined_role:
        profile.roles.remove(undefined_role)


class TechnicalSpecification(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="technical_specifications",
        verbose_name="Проект",
    )
    executor = models.ForeignKey(
        "auth.User",
        on_delete=models.CASCADE,
        verbose_name="Исполнитель",
    )
    stages = models.ManyToManyField(
        ProjectStage,
        verbose_name="Оплачиваемые стадии",
    )
    contract_number = models.CharField("Номер договора", max_length=255)
    customer_position = models.CharField("Должность заказчика", max_length=255, blank=True, default="")
    manager_position = models.CharField("Должность руководителя работ", max_length=255, blank=True, default="")
    file = models.FileField("Файл ТЗ", upload_to="ts_documents/")
    created_at = models.DateTimeField("Дата формирования", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"ТЗ #{self.id} (Проект {self.project_id})"


@receiver(post_delete, sender=TechnicalSpecification)
def delete_ts_file(sender, instance, *args, **kwargs):
    if instance.file:
        instance.file.delete(save=False)
