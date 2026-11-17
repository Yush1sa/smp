<script setup>
import axios from "axios";
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { toast } from "vue3-toastify";
import { errorText } from "@/utils/errors.js";

import ProjectForm from "@/components/ProjectForm.vue";
import ProjectStages from "@/components/ProjectStages.vue";

const route = useRoute();
const router = useRouter();

const project = ref(null);
const users = ref([]);
const loading = ref(true);
const isEditing = ref(false);

const projectId = computed(() => route.params.id);
const usersMap = computed(() => new Map(users.value.map(u => [u.id, u.username])));
const userName = (id) => usersMap.value.get(id) ?? "—";
const formatDate = (val) => val ? new Date(val).toLocaleDateString("ru-RU") : "—";


async function fetchProject() {
  loading.value = true;
  try {
    const { data } = await axios.get(`/api/projects/${projectId.value}/`);
    project.value = data;
  } catch (error) {
    toast.error("Проект не найден", { autoClose: 2000, position: "top-center" });
    router.push("/projects");
  } finally {
    loading.value = false;
  }
}

async function onProjectUpdate(formData) {
  try {
    const { data } = await axios.patch(`/api/projects/${projectId.value}/`, formData);
    project.value = data;
    isEditing.value = false;
    toast.success("Изменения сохранены", { autoClose: 2000, position: "top-center" });
  } catch (error) {
    toast.error(errorText(error), { autoClose: 2000, position: "top-center" });
  }
}

async function onProjectRemove() {
  if (!confirm(`Удалить проект «${project.value.title}» вместе с этапами и задачами?`)) return;

  try {
    await axios.delete(`/api/projects/${projectId.value}/`);
    toast.success("Проект удалён", { autoClose: 2000, position: "top-center" });
    router.push("/projects");
  } catch (error) {
    toast.error(errorText(error), { autoClose: 2000, position: "top-center" });
  }
}

onMounted(async () => {
  try {
    const r = await axios.get("/api/users/");
    users.value = Array.isArray(r.data) ? r.data : r.data.results;
  } catch {
    toast.error("Не удалось загрузить пользователей", { autoClose: 2000, position: "top-center" });
  }
  await fetchProject();
});
</script>

<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <button class="btn btn-outline-secondary btn-sm" @click="router.push('/projects')">
        ← К списку проектов
      </button>

      <div v-if="project && !isEditing" class="d-flex gap-2">
        <button class="btn btn-primary btn-sm" @click="isEditing = true">
          Редактировать
        </button>
        <button class="btn btn-outline-danger btn-sm" @click="onProjectRemove">
          Удалить
        </button>
      </div>
    </div>

    <div v-if="loading" class="text-center py-5 text-body-secondary">
      Загрузка информации о проекте...
    </div>

    <div v-else-if="project" class="card">
      <div class="card-header bg-light py-3">
        <h1 class="h5 mb-0">
          {{ isEditing ? "Редактирование проекта" : project.title }}
        </h1>
      </div>

      <div class="card-body">
        <ProjectForm
          v-if="isEditing"
          :initial="project"
          :users="users"
          submit-label="Сохранить изменения"
          @submit="onProjectUpdate"
          @cancel="isEditing = false"
        />

        <div v-else class="row g-3">
          <div class="col-md-6">
            <div class="text-body-secondary small">Срок реализации</div>
            <div class="fw-semibold">{{ formatDate(project.dbeg) }} – {{ formatDate(project.dend) }}</div>
          </div>

          <div class="col-md-3">
            <div class="text-body-secondary small">Менеджер</div>
            <div class="fw-semibold">{{ userName(project.manager) }}</div>
          </div>

          <div class="col-md-3">
            <div class="text-body-secondary small">Заказчик</div>
            <div class="fw-semibold">{{ userName(project.customer) }}</div>
          </div>

          <hr class="my-2 text-body-tertiary" />

          <div class="col-6 col-md-3">
            <div class="text-body-secondary small">Код структуры</div>
            <div>{{ project.structure_code ?? "—" }}</div>
          </div>

          <div class="col-6 col-md-3">
            <div class="text-body-secondary small">КОСГУ</div>
            <div>{{ project.kosgu ?? "—" }}</div>
          </div>

          <div class="col-6 col-md-3">
            <div class="text-body-secondary small">КПС</div>
            <div>{{ project.kps ?? "—" }}</div>
          </div>

          <div class="col-6 col-md-3">
            <div class="text-body-secondary small">Сводная заявка</div>
            <div>{{ project.summ_application ?? "—" }}</div>
          </div>

          <div class="col-md-6">
            <div class="text-body-secondary small">Статья финансирования</div>
            <div>{{ project.funding_article || "—" }}</div>
          </div>

          <div class="col-md-6">
            <div class="text-body-secondary small">Способ отражения</div>
            <div>{{ project.reflect_method || "—" }}</div>
          </div>
        </div>
      </div>
    </div>
    
    <ProjectStages v-if="project" :project-id="project.id" />
  </div>
</template>
