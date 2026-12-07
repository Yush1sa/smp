<script setup>
import axios from "axios";
import { computed, onMounted, ref, watch } from "vue";
import { Modal } from "bootstrap";

import { usePaginatedList } from "@/composables/usePaginatedList.js";
import Pagination from "@/components/Pagination.vue";
import ProjectForm from "@/components/ProjectForm.vue";
import { PAGE_SIZE_PROJECTS } from "@/constants.js";
import {useTableFilters} from "@/composables/useTableFilters.js";

const users = ref([]);
const addModalEl = ref(null);
let addModal = null;

const usersMap = computed(() => new Map(users.value.map((u) => [u.id, u.full_name])));
const userName = (id) => usersMap.value.get(id) ?? "—";
const formatDate = (val) => (val ? new Date(val).toLocaleDateString("ru-RU") : "—");

const {
  items: projects,
  total,
  page,
  totalPages,
  fetchList: fetchProjects,
  stepBackIfLastRemoved,
} = usePaginatedList({
  url: "/api/projects/",
  pageSize: PAGE_SIZE_PROJECTS,
  params: () => cleanParams(),
});

const { filters, cleanParams, resetFilters } = useTableFilters(
  () => ({
    title__icontains: "",
    dbeg__gte: "",
    dend__lte: "",
    person: "",
  }),
  { page, fetchList: fetchProjects }
);

async function onProjectAdd(data) {
  await axios.post("/api/projects/", data);
  addModal.hide();
  await fetchProjects();
}

async function onProjectRemove(project) {
  if (!confirm(`Удалить проект «${project.title}» вместе с этапами и задачами?`)) return;

  await axios.delete(`/api/projects/${project.id}/`);
  stepBackIfLastRemoved();
}

function openAddModal() {
  addModal.show();
}

watch(page, fetchProjects);

onMounted(async () => {
  addModal = new Modal(addModalEl.value);
  const r = await axios.get("/api/users/");
  users.value = Array.isArray(r.data) ? r.data : r.data.results;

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
      <button class="btn btn-primary" @click="openAddModal">Добавить проект</button>
    </div>

    <div class="card">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>Название</th>
              <th class="text-nowrap" style="width: 290px">Срок</th>
              <th style="width: 200px">Менеджер</th>
              <th style="width: 200px">Заказчик</th>
              <th style="width: 90px"></th>
            </tr>
            <tr>
              <th>
                <input
                  v-model.trim="filters.title__icontains"
                  type="text"
                  class="form-control form-control-sm"
                  placeholder="Поиск по названию..."
                />
              </th>
              <th>
                <div class="d-flex gap-1">
                  <input
                    v-model="filters.dbeg__gte"
                    type="date"
                    class="form-control form-control-sm"
                    title="Дата начала от"
                  />
                  <input
                    v-model="filters.dend__lte"
                    type="date"
                    class="form-control form-control-sm"
                    title="Дата окончания до"
                  />
                </div>
              </th>
              <th colspan="2">
                <select v-model="filters.person" class="form-select form-select-sm">
                  <option value="">Все (менеджер или заказчик)</option>
                  <option v-for="u in users" :key="u.id" :value="u.id">
                    {{ u.full_name }}
                  </option>
                </select>
              </th>
              <th class="text-end">
                <button
                  type="button"
                  class="btn btn-sm btn-outline-secondary"
                  @click="resetFilters"
                >
                  Сброс
                </button>
              </th>
            </tr>
          </thead>
          <tbody class="opacity-100">
            <tr
              v-for="item in projects"
              :key="item.id"
              class="project-row position-relative"
            >
              <td class="fw-semibold">
                <router-link
                  :to="`/projects/${item.id}`"
                  class="stretched-link text-decoration-none text-reset"
                >
                  {{ item.title }}
                </router-link>
              </td>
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
            <tr v-if="!projects.length">
              <td colspan="5" class="text-center text-body-secondary py-5">
                Проектов не найдено.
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
          <ProjectForm
            :users="users"
            submit-label="Добавить проект"
            @submit="onProjectAdd"
            @cancel="addModal.hide()"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.project-row { cursor: pointer; }
</style>
