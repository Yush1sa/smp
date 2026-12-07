from decimal import Decimal

from django.contrib.auth.models import User

from app import settings
from generator_ts.models import Project, ProjectStage, StageTask
from io import BytesIO
from docxtpl import DocxTemplate, Listing

def _fmt_date(d):
    return d.strftime("%d.%m.%Y") if d else "—"

def generate_ts(project: Project,
                executor_id: int,
                paid_stage_ids: list[int],
                contract_number: str = "",
                customer_position: str = "",
                manager_position: str = ""
                ) -> BytesIO:

    executor = User.objects.get(id=executor_id)

    stages_data = []
    stages = (ProjectStage.objects
              .filter(id__in=paid_stage_ids, project=project)
              .order_by("stage_number"))

    for stage in stages:
        tasks = StageTask.objects.filter(stage=stage, executor=executor)

        cost = sum((t.cost for t in tasks), Decimal("0"))
        cost_str = f"{cost:.2f}".replace(".", ",") if cost > 0 else "—"

        tasks_str = "\n".join(
            f"{t.task_number}. {t.description}" for t in tasks
        )

        stages_data.append({
            "num": stage.stage_number,
            "title": stage.title,
            "exec_deadline": _fmt_date(stage.executor_deadline),
            "cust_deadline": _fmt_date(stage.customer_deadline),
            "cost": cost_str,
            "result": stage.result,
            "material_result": stage.material_result ,
            "tasks_text": Listing(tasks_str),
        }
        )

    context = {
        "contract_number": contract_number,
        "project_title": project.title,
        "stages": stages_data,
        "customer_position": customer_position,
        "manager_position": manager_position,
        "manager_name": project.manager.profile.short_fio,
        "customer_name": project.customer.profile.short_fio,
        "executor_name": executor.profile.short_fio
    }
    
    template = settings.BASE_DIR / "templates" / "docx" / "ts_template.docx"
    doc = DocxTemplate(template)
    doc.render(context)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

