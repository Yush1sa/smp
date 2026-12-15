<script setup>
import axios from "axios";
import { onMounted, ref, watch } from "vue";
import { Modal } from "bootstrap";
import { usePaginatedList } from "@/composables/usePaginatedList.js";
import { useTableFilters } from "@/composables/useTableFilters.js";

import Pagination from "@/components/Pagination.vue";
import TaskForm from "@/components/TaskForm.vue";

const props = defineProps({
  stageId: { type: [String, Number], required: true },
});

const users = ref([]);
const stageExecutors = ref([]);
const stats = ref(null);

const formatCost = (val) =>
  val != null ? `${Number(val).toLocaleString("ru-RU", { minimumFractionDigits: 2 })} ₽` : "—";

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
  params: () => ({
    stage: props.stageId,
    ...cleanParams(),
  }),
});

async function fetchStats() {
  const { data } = await axios.get("/api/tasks/stats/", {
    params: {
      stage: props.stageId,
      ...cleanParams(),
    },
  });
  stats.value = data;
}



const { filters, cleanParams, resetFilters } = useTableFilters(
  () => ({
    task_number: "",
    description__icontains: "",
    executor: "",
    cost__gte: "",
    cost__lte: "",
  }),
  { page, fetchList: () => Promise.all([fetchTasks(), fetchStats()]) }
);



watch(page, fetchTasks);

async function fetchUsers() {
  if (users.value.length) return;
  const { data } = await axios.get("/api/users/");
  users.value = Array.isArray(data) ? data : data.results;
}

async function fetchStageExecutors() {
  const { data } = await axios.get("/api/tasks/executors/", {
    params: { stage: props.stageId },
  });
  stageExecutors.value = data;
}

const refresh = () => Promise.all([fetchTasks(), fetchStageExecutors(), fetchStats()]);

const modalEl = ref(null);
let modal = null;
const activeTask = ref(null);
const isEditing = ref(false);

async function openAddModal() {
  const { data } = await axios.get("/api/tasks/next-number/", {
    params: { stage: props.stageId },
  });
  activeTask.value = { task_number: data.next_number, executor: null, cost: "", description: "" };
  isEditing.value = true;
  await fetchUsers()
  modal.show();
}

function openDetailModal(task) {
  activeTask.value = { ...task };
  isEditing.value = false;
  modal.show();
}

async function onTaskSave(payload) {
  if (activeTask.value.id) {
    const { data } = await axios.patch(`/api/tasks/${activeTask.value.id}/`, payload);
    activeTask.value = data;
    isEditing.value = false;
  } else {
    await axios.post("/api/tasks/", { ...payload, stage: props.stageId });
    modal.hide();
  }
  await refresh();
}

async function onTaskRemove(task) {
  if (!confirm(`Удалить задачу №${task.task_number}?`)) return;
  await axios.delete(`/api/tasks/${task.id}/`);
  modal?.hide();
  stepBackIfLastRemoved();
  await Promise.all([fetchStageExecutors(), fetchStats()]);
}

onMounted(async () => {
  modal = new Modal(modalEl.value);
  await refresh();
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

    <div v-if="stats" class="row g-2 mb-3">
      <div class="col-6 col-md-3">
        <div class="card card-body py-2 px-3">
          <div class="text-body-secondary small">Задач / Исполнителей</div>
          <div class="fw-semibold">{{ stats.count }} / {{ stats.executors_count }}</div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card card-body py-2 px-3">
          <div class="text-body-secondary small">Общая стоимость</div>
          <div class="fw-semibold">{{ formatCost(stats.total_cost) }}</div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card card-body py-2 px-3">
          <div class="text-body-secondary small">Средняя стоимость</div>
          <div class="fw-semibold">{{ formatCost(stats.avg_cost) }}</div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card card-body py-2 px-3">
          <div class="text-body-secondary small">Мин. / Макс.</div>
          <div class="fw-semibold">
            {{ formatCost(stats.min_cost) }} – {{ formatCost(stats.max_cost) }}
          </div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th style="width: 85px">№</th>
              <th>Содержание задачи</th>
              <th style="width: 180px">Исполнитель</th>
              <th style="width: 210px">Стоимость</th>
              <th style="width: 90px"></th>
            </tr>
            <tr>
              <th>
                <input
                  v-model="filters.task_number"
                  type="number"
                  min="1"
                  class="form-control form-control-sm"
                  placeholder="№"
                />
              </th>
              <th>
                <input
                  v-model.trim="filters.description__icontains"
                  type="text"
                  class="form-control form-control-sm"
                  placeholder="Поиск..."
                />
              </th>
              <th>
                <select v-model="filters.executor" class="form-select form-select-sm">
                  <option value="">Все</option>
                  <option v-for="u in stageExecutors" :key="u.id" :value="u.id">
                    {{ u.full_name }}
                  </option>
                </select>
              </th>
              <th class="d-flex gap-1">
                <input
                  v-model="filters.cost__gte"
                  type="number"
                  min="0"
                  class="form-control form-control-sm"
                  placeholder="От"
                />
                <input
                  v-model="filters.cost__lte"
                  type="number"
                  min="0"
                  class="form-control form-control-sm"
                  placeholder="До"
                />
              </th>
              <th class="text-end">
                <button type="button" class="btn btn-sm btn-outline-secondary" @click="resetFilters">
                  Сброс
                </button>
              </th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="task in tasks"
              :key="task.id"
              role="button"
              @click="openDetailModal(task)"
            >
              <td class="fw-semibold">{{ task.task_number }}</td>
              <td class="text-truncate" style="max-width: 350px">{{ task.description }}</td>
              <td class="text-nowrap">{{ task.executor_name || "—" }}</td>
              <td class="text-nowrap">{{ formatCost(task.cost) }}</td>
              <td class="text-end">
                <button class="btn btn-sm btn-outline-danger" @click.stop="onTaskRemove(task)">
                  Удалить
                </button>
              </td>
            </tr>
            <tr v-if="!tasks.length">
              <td colspan="5" class="text-center text-body-secondary py-4">Задач не найдено.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <Pagination class="mt-3" v-model:page="page" :total-pages="totalPages" />

    <div ref="modalEl" class="modal fade" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div v-if="activeTask" class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title fs-5">
              <template v-if="!activeTask.id">Новая задача</template>
              <template v-else-if="isEditing">Редактирование задачи №{{ activeTask.task_number }}</template>
              <template v-else>Задача №{{ activeTask.task_number }}</template>
            </h3>
            <button class="btn-close" data-bs-dismiss="modal"></button>
          </div>

          <div class="modal-body">
            <TaskForm
              v-if="isEditing"
              :initial="activeTask"
              :users="users"
              :submit-label="activeTask.id ? 'Сохранить изменения' : 'Добавить задачу'"
              @submit="onTaskSave"
              @cancel="activeTask.id ? (isEditing = false) : modal.hide()"
            />

            <div v-else class="row g-3">
              <div class="col-md-6">
                <div class="text-body-secondary small">Исполнитель</div>
                <div class="fw-semibold">{{ activeTask.executor_name || "—" }}</div>
              </div>
              <div class="col-md-6">
                <div class="text-body-secondary small">Стоимость</div>
                <div class="fw-semibold">{{ formatCost(activeTask.cost) }}</div>
              </div>
              <div class="col-12">
                <div class="text-body-secondary small">Содержание задачи</div>
                <div class="text-break" style="white-space: pre-line">{{ activeTask.description }}</div>
              </div>
            </div>
          </div>

          <div v-if="!isEditing" class="modal-footer justify-content-between">
            <button class="btn btn-outline-danger btn-sm" @click="onTaskRemove(activeTask)">
              Удалить
            </button>
            <div class="d-flex gap-2">
              <button class="btn btn-outline-secondary btn-sm" data-bs-dismiss="modal">Закрыть</button>
              <button class="btn btn-primary btn-sm" @click="isEditing = true">Редактировать</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
