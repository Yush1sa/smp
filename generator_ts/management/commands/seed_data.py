import random
import re
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from faker import Faker
from tqdm import tqdm
from transliterate import translit

from generator_ts.models import Profile, Project, ProjectStage, Role, StageTask


class Command(BaseCommand):
    help = "Генерирует не менее 1000 записей в основных таблицах БД"

    def handle(self, *args, **options):
        self.fake = Faker("ru_RU")
        self.user_roles_map = {}

        self._ensure_roles()
        users, profiles_map = self._create_users(count=1000)
        projects = self._create_projects(users, count=1000)
        stages = self._create_stages(projects, stages_per_project=2)
        tasks_count = self._create_tasks(stages, users, tasks_per_stage=2)
        self._assign_roles(profiles_map)


    def _ensure_roles(self):
        for role_id, role_name in Role.Choices.choices:
            Role.objects.get_or_create(id=role_id, defaults={"name": role_name})

    def _create_users(self, count: int):
        common_password = make_password("123")
        users_to_create = []
        fios = []

        for i in tqdm(range(count), desc="Пользователи"):
            if random.choice([True, False]):
                last_name = self.fake.last_name_male()
                first_name = self.fake.first_name_male()
                middle_name = self.fake.middle_name_male()
            else:
                last_name = self.fake.last_name_female()
                first_name = self.fake.first_name_female()
                middle_name = self.fake.middle_name_female()

            fio = f"{last_name} {first_name} {middle_name}"

            slug = translit(f"{last_name}_{first_name}", "ru", reversed=True).lower()
            slug = re.sub(r"[^a-z0-9_]", "", slug)
            username = f"{slug}_{i}"

            users_to_create.append(
                User(
                    username=username,
                    email=f"{username}@yandex.ru",
                    first_name=first_name,
                    last_name=last_name,
                    password=common_password,
                )
            )
            fios.append(fio)

        users = User.objects.bulk_create(users_to_create)
        profiles = Profile.objects.bulk_create(
            [Profile(user=user, fio=fio) for user, fio in zip(users, fios)]
        )

        self.user_roles_map = {u.id: set() for u in users}
        profiles_map = {p.user_id: p for p in profiles}
        return users, profiles_map

    def _create_projects(self, users: list, count: int):
        funding_articles = [
            "Субсидии на выполнение государственного задания",
            "Средства от приносящей доход деятельности",
            "Грант Российского научного фонда",
            "Целевая субсидия на НИОКР",
        ]
        reflect_methods = [
            "В составе расходов текущего периода",
            "Капитализация в стоимость НМА",
            "Отнесение на себестоимость работ",
        ]

        projects_to_create = []
        for i in tqdm(range(count), desc="Проекты"):
            dbeg = self.fake.date_between(start_date="-2y", end_date="+2m")
            dend = dbeg + timedelta(days=random.randint(30, 180))
            manager, customer = random.sample(users, 2)

            self.user_roles_map[manager.id].add(Role.Choices.MANAGER)
            self.user_roles_map[customer.id].add(Role.Choices.CUSTOMER)

            projects_to_create.append(
                Project(
                    title=f"Проект №{i + 1}: {self.fake.catch_phrase()}",
                    dbeg=dbeg,
                    dend=dend,
                    manager=manager,
                    customer=customer,
                    structure_code=random.randint(100, 999),
                    kosgu=random.choice([226, 290, 310, 320]),
                    kps=random.randint(1000, 9999),
                    summ_application=random.randint(1, 500),
                    funding_article=random.choice(funding_articles),
                    reflect_method=random.choice(reflect_methods),
                )
            )

        return Project.objects.bulk_create(projects_to_create)

    def _create_stages(self, projects: list, stages_per_project: int):
        material_results = [
            "Отчёт о НИР на электронном носителе",
            "Исходный код программного модуля и документация",
            "Протокол испытаний и акт приёмки",
        ]

        stages_to_create = []
        for project in tqdm(projects, desc="Этапы"):
            step = (project.dend - project.dbeg) // stages_per_project
            for stage_num in range(1, stages_per_project + 1):
                end_d = project.dbeg + step * stage_num
                stages_to_create.append(
                    ProjectStage(
                        project=project,
                        stage_number=stage_num,
                        title=f"Этап {stage_num}: {self.fake.bs().capitalize()}",
                        executor_deadline=end_d,
                        customer_deadline=end_d + timedelta(days=random.randint(2, 7)),
                        result=self.fake.sentence(nb_words=10),
                        material_result=random.choice(material_results),
                    )
                )

        return ProjectStage.objects.bulk_create(stages_to_create)

    def _create_tasks(self, stages: list, users: list, tasks_per_stage: int):
        tasks_to_create = []
        for stage in tqdm(stages, desc="Задачи"):
            for task_num in range(1, tasks_per_stage + 1):
                executor = random.choice(users)
                self.user_roles_map[executor.id].add(Role.Choices.EXECUTOR)

                tasks_to_create.append(
                    StageTask(
                        stage=stage,
                        task_number=task_num,
                        executor=executor,
                        cost=Decimal(random.randint(5000, 150000)),
                        description=self.fake.sentence(nb_words=12),
                    )
                )

        StageTask.objects.bulk_create(tasks_to_create, batch_size=1000)
        return len(tasks_to_create)

    def _assign_roles(self, profiles_map: dict):
        through_model = Profile.roles.through
        role_links = []

        for user_id, role_ids in tqdm(self.user_roles_map.items(), desc="Роли"):
            profile = profiles_map[user_id]
            target_roles = role_ids or {Role.Choices.UNDEFINED}
            for r_id in target_roles:
                role_links.append(through_model(profile_id=profile.id, role_id=r_id))

        through_model.objects.bulk_create(role_links, ignore_conflicts=True)
