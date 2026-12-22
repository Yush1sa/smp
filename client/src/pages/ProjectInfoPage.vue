<script setup>
import axios from "axios";
import {computed, onMounted, ref} from "vue";
import {useRoute, useRouter} from "vue-router";
import {Modal} from "bootstrap";
import {toast} from "vue3-toastify";
import {errorText} from "@/utils/errors.js";

import ProjectForm from "@/components/ProjectForm.vue";
import ProjectStages from "@/components/ProjectStages.vue";

const route = useRoute();
const router = useRouter();

const project = ref(null);
const users = ref([]);
const isEditing = ref(false);

const imageModalEl = ref(null);
let imageModal = null;

const projectId = computed(() => route.params.id);
const usersMap = computed(() => new Map(users.value.map((u) => [u.id, u.full_name])));
const userName = (id) => usersMap.value.get(id) ?? "—";
const formatDate = (val) => val ? new Date(val).toLocaleDateString("ru-RU") : "—";

async function fetchProject() {
  const {data} = await axios.get(`/api/projects/${projectId.value}/`);
  project.value = data;
}

async function fetchUsers() {
  const r = await axios.get("/api/users/");
  users.value = Array.isArray(r.data) ? r.data : r.data.results;
}

async function onProjectUpdate(formData) {
  try {
    const {data} = await axios.patch(`/api/projects/${projectId.value}/`, formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    project.value = data;
    isEditing.value = false;
    toast.success("Изменения сохранены", {autoClose: 2000, position: "top-center"});
  } catch (error) {
    toast.error(errorText(error), {autoClose: 2000, position: "top-center"});
  }
}

async function onProjectRemove() {
  if (!confirm(`Удалить проект «${project.value.title}» вместе с этапами и задачами?`)) return;

  try {
    await axios.delete(`/api/projects/${projectId.value}/`);
    toast.success("Проект удалён", {autoClose: 2000, position: "top-center"});
    router.push("/projects");
  } catch (error) {
    toast.error(errorText(error), {autoClose: 2000, position: "top-center"});
  }
}

onMounted(async () => {
  imageModal = new Modal(imageModalEl.value);
  await fetchUsers();
  await fetchProject();
});
</script>

<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <router-link to="/projects" class="btn btn-outline-secondary btn-sm">
        ← К списку проектов
      </router-link>

      <router-link :to="`/projects/${projectId}/generate-ts`" class="btn btn-outline-info btn-sm">
        Формирование технического задания
      </router-link>

      <div v-if="project && !isEditing" class="d-flex gap-2">
        <button class="btn btn-primary btn-sm" @click="isEditing = true">
          Редактировать
        </button>
        <button class="btn btn-outline-danger btn-sm" @click="onProjectRemove">
          Удалить
        </button>
      </div>
    </div>

    <div v-if="project" class="card">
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
          <div class="col-md-4 d-flex align-items-center justify-content-center">
            <img
                v-if="project.picture"
                :src="project.picture"
                class="rounded border object-fit-contain bg-light"
                style="max-height: 170px; max-width: 100%; cursor: zoom-in"
                @click="imageModal.show()"
            />
            <div
                v-else
                class="w-100 rounded border bg-light d-flex align-items-center justify-content-center text-body-secondary small"
                style="height: 170px"
            >
              Нет изображения
            </div>
          </div>

          <div class="col-md-8 d-flex flex-column justify-content-center">
            <div class="row g-3">
              <div class="col-12">
                <div class="text-body-secondary small">Срок реализации</div>
                <div class="fw-semibold">{{ formatDate(project.dbeg) }} – {{ formatDate(project.dend) }}</div>
              </div>

              <div class="col-sm-12">
                <div class="text-body-secondary small">Менеджер</div>
                <div class="fw-semibold">{{ userName(project.manager) }}</div>
              </div>

              <div class="col-sm-12">
                <div class="text-body-secondary small">Заказчик</div>
                <div class="fw-semibold">{{ userName(project.customer) }}</div>
              </div>
            </div>
          </div>

          <hr class="my-2 text-body-tertiary"/>

          <div class="col-6 col-md-3">
            <div class="text-body-secondary small">Код структуры</div>
            <div>{{ project.structure_code ?? "—" }}</div>
          </div>

          <div class="col-6 col-md-4">
            <div class="text-body-secondary small">КОСГУ</div>
            <div>{{ project.kosgu ?? "—" }}</div>
          </div>

          <div class="col-6 col-md-4">
            <div class="text-body-secondary small">КПС</div>
            <div>{{ project.kps ?? "—" }}</div>
          </div>

          <div class="col-6 col-md-3">
            <div class="text-body-secondary small">Сводная заявка</div>
            <div>{{ project.summ_application ?? "—" }}</div>
          </div>

          <div class="col-md-4">
            <div class="text-body-secondary small">Статья финансирования</div>
            <div>{{ project.funding_article || "—" }}</div>
          </div>

          <div class="col-md-4">
            <div class="text-body-secondary small">Способ отражения</div>
            <div>{{ project.reflect_method || "—" }}</div>
          </div>
        </div>
      </div>
    </div>

    <ProjectStages v-if="project" :project-id="project.id"/>

    <div ref="imageModalEl" class="modal fade" tabindex="-1">
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ project?.title }}</h5>
            <button class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body text-center">
            <img
                v-if="project?.picture"
                :src="project.picture"
                class="w-100 object-fit-contain"
                style="height: 65vh"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
