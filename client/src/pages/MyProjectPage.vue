<script setup>
import axios from "axios";
import { computed, onMounted, ref, watch } from "vue";
import { useRouter } from "vue-router";
import { Modal } from "bootstrap";
import { toast } from "vue3-toastify";
import { usePaginatedList } from "@/composables/usePaginatedList.js";

import Pagination from "@/components/Pagination.vue";
import ProjectForm from "@/components/ProjectForm.vue";
import {useActions} from "@/composables/useActions.js";
import {PAGE_SIZE_PROJECTS} from "@/constants.js";

const router = useRouter();

const users = ref([]);

const addModalEl = ref(null);
let addModal = null;


const usersMap = computed(() => new Map(users.value.map(u => [u.id, u.username])));
const userName = (id) => usersMap.value.get(id) ?? "—";
const formatDate = (val) => val ? new Date(val).toLocaleDateString("ru-RU") : "—";

const {
  items: projects, total, loading, page, totalPages,
  fetchList: fetchProjects, stepBackIfLastRemoved,
} = usePaginatedList({
  url: "/api/projects/",
  pageSize: PAGE_SIZE_PROJECTS,
});

const { handleAction } = useActions(fetchProjects);

async function onProjectAdd(data) {
  await handleAction(async () => {
    await axios.post("/api/projects/", data);
    addModal.hide();
  }, "Проект добавлен");
}

async function onProjectRemove(project) {
  if (!confirm(`Удалить проект «${project.title}» вместе с этапами и задачами?`)) return;
  
  await handleAction(async () => {
    await axios.delete(`/api/projects/${project.id}/`);
    stepBackIfLastRemoved()
  }, "Проект удалён");
}

watch(page, fetchProjects);

onMounted(async () => {
  addModal = new Modal(addModalEl.value);
  try {
    const r = await axios.get("/api/users/");
    users.value = Array.isArray(r.data) ? r.data : r.data.results;
  } catch {
    toast.error("Не удалось загрузить пользователей", { autoClose: 2000, position: 'top-center' });
  }
  await fetchProjects();
});

</script>

<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <div>
        <h1 class="h4 mb-0">Проекты</h1>
        <div class="text-body-secondary small">Всего: {{ total }}</div>
      </div>
      <button class="btn btn-primary" @click="addModal.show()">Добавить проект</button>
    </div>

    <div class="card">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>Название</th>
              <th class="text-nowrap">Срок</th>
              <th>Менеджер</th>
              <th>Заказчик</th>
              <th></th>
            </tr>
          </thead>
          <tbody :class="{ 'opacity-50': loading }">
            <tr v-for="item in projects" :key="item.id"
                class="project-row" @click="router.push(`/projects/${item.id}`)">
              <td class="fw-semibold">{{ item.title }}</td>
              <td class="text-nowrap">
                {{ formatDate(item.dbeg) }} – {{ formatDate(item.dend) }}
              </td>
              <td>{{ userName(item.manager) }}</td>
              <td>{{ userName(item.customer) }}</td>
              <td class="text-end">
                <button class="btn btn-sm btn-outline-danger" @click.stop="onProjectRemove(item)">
                  Удалить
                </button>
              </td>
            </tr>
            <tr v-if="!projects.length && !loading">
              <td colspan="5" class="text-center text-body-secondary py-5">
                Проектов пока нет. Нажмите «Добавить проект», чтобы создать первый.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="mt-3">
      <Pagination v-model:page="page" :total-pages="totalPages" />
    </div>
  </div>

  <div ref="addModalEl" class="modal fade" tabindex="-1" aria-labelledby="addProjectTitle">
    <div class="modal-dialog modal-lg">
      <div class="modal-content">
        <div class="modal-header">
          <h2 id="addProjectTitle" class="modal-title fs-5">Новый проект</h2>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <ProjectForm :users="users" submit-label="Добавить проект"
                       @submit="onProjectAdd" @cancel="addModal.hide()" />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.project-row { cursor: pointer; }
</style>
