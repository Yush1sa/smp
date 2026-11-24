<script setup>
import axios from "axios";
import { computed, onMounted, ref, watch } from "vue";
import { Modal } from "bootstrap";
import { usePaginatedList } from "@/composables/usePaginatedList.js";

import Pagination from "@/components/Pagination.vue";
import TaskForm from "@/components/TaskForm.vue";

const props = defineProps({
  stageId: { type: [String, Number], required: true },
});

const {
  items: tasks,
  total,
  page,
  totalPages,
  fetchList: fetchTasks,
  stepBackIfLastRemoved,
} = usePaginatedList({
  url: "/api/tasks/",
  pageSize: 5,
  params: () => ({ stage: props.stageId }),
});

const users = ref([]);
const usersMap = computed(() => new Map(users.value.map((u) => [u.id, u.username])));
const userName = (id) => usersMap.value.get(id) ?? "—";
const formatCost = (val) =>
  val != null ? `${Number(val).toLocaleString("ru-RU", { minimumFractionDigits: 2 })} ₽` : "—";

const addModalEl = ref(null);
let addModal = null;
const emptyTask = () => ({
  task_number: tasks.value.length
    ? Math.max(...tasks.value.map((t) => t.task_number)) + 1
    : 1,
  executor: null,
  cost: "",
  description: "",
});
const newTask = ref(emptyTask());

const detailModalEl = ref(null);
let detailModal = null;
const selectedTask = ref(null);
const isEditing = ref(false);

async function fetchUsers() {
  const r = await axios.get("/api/users/");
  users.value = Array.isArray(r.data) ? r.data : r.data.results;
}

function openAddModal() {
  newTask.value = emptyTask();
  addModal.show();
}

function openDetailModal(task) {
  selectedTask.value = { ...task };
  isEditing.value = false;
  detailModal.show();
}

async function onTaskAdd(payload) {
  await axios.post("/api/tasks/", {
    ...payload,
    stage: props.stageId,
  });
  addModal.hide();
  await fetchTasks();
}

async function onTaskUpdate(payload) {
  const { data } = await axios.patch(`/api/tasks/${selectedTask.value.id}/`, payload);
  selectedTask.value = data;
  isEditing.value = false;
  await fetchTasks();
}

async function onTaskRemove(task) {
  if (!confirm(`Удалить задачу №${task.task_number}?`)) return;

  await axios.delete(`/api/tasks/${task.id}/`);
  detailModal?.hide();
  stepBackIfLastRemoved();
}

watch(page, fetchTasks);

onMounted(async () => {
  addModal = new Modal(addModalEl.value);
  detailModal = new Modal(detailModalEl.value);
  await fetchUsers();
  await fetchTasks();
});
</script>

<template>
  <div class="mt-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h2 class="h5 mb-0">Задачи этапа ({{ total }})</h2>
      <button class="btn btn-primary btn-sm" @click="openAddModal">
        Добавить задачу
      </button>
    </div>

    <div class="card">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th class="text-nowrap" style="width: 70px">№</th>
              <th>Содержание задачи</th>
              <th class="text-nowrap">Исполнитель</th>
              <th class="text-nowrap">Стоимость</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="task in tasks"
              :key="task.id"
              style="cursor: pointer"
              @click="openDetailModal(task)"
            >
              <td class="fw-semibold">{{ task.task_number }}</td>
              <td style="max-width: 350px">
                <div class="text-truncate">{{ task.description }}</div>
              </td>
              <td class="text-nowrap">{{ userName(task.executor) }}</td>
              <td class="text-nowrap">{{ formatCost(task.cost) }}</td>
              <td class="text-end text-nowrap">
                <button
                  class="btn btn-sm btn-outline-danger"
                  @click.stop="onTaskRemove(task)"
                >
                  Удалить
                </button>
              </td>
            </tr>
            <tr v-if="!tasks.length">
              <td colspan="5" class="text-center text-body-secondary py-4">
                Задач пока нет. Нажмите «Добавить задачу», чтобы создать первую.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="mt-3">
      <Pagination v-model:page="page" :total-pages="totalPages" />
    </div>

    <div ref="addModalEl" class="modal fade" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title fs-5">Новая задача</h3>
            <button class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <TaskForm
              :initial="newTask"
              :users="users"
              submit-label="Добавить задачу"
              @submit="onTaskAdd"
              @cancel="addModal.hide()"
            />
          </div>
        </div>
      </div>
    </div>

    <div ref="detailModalEl" class="modal fade" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div v-if="selectedTask" class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title fs-5">
              {{ isEditing ? `Редактирование задачи №${selectedTask.task_number}` : `Задача №${selectedTask.task_number}` }}
            </h3>
            <button class="btn-close" data-bs-dismiss="modal"></button>
          </div>

          <div class="modal-body">
            <TaskForm
              v-if="isEditing"
              :initial="selectedTask"
              :users="users"
              submit-label="Сохранить изменения"
              @submit="onTaskUpdate"
              @cancel="isEditing = false"
            />

            <div v-else class="row g-3">
              <div class="col-md-6">
                <div class="text-body-secondary small">Исполнитель</div>
                <div class="fw-semibold">{{ userName(selectedTask.executor) }}</div>
              </div>

              <div class="col-md-6">
                <div class="text-body-secondary small">Стоимость</div>
                <div class="fw-semibold">{{ formatCost(selectedTask.cost) }}</div>
              </div>

              <div class="col-12">
                <div class="text-body-secondary small">Содержание задачи</div>
                <div class="text-break" style="white-space: pre-line">
                  {{ selectedTask.description }}
                </div>
              </div>
            </div>
          </div>

          <div v-if="!isEditing" class="modal-footer justify-content-between">
            <button class="btn btn-outline-danger btn-sm" @click="onTaskRemove(selectedTask)">
              Удалить
            </button>
            <div class="d-flex gap-2">
              <button class="btn btn-outline-secondary btn-sm" data-bs-dismiss="modal">
                Закрыть
              </button>
              <button class="btn btn-primary btn-sm" @click="isEditing = true">
                Редактировать
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
