<script setup>
import axios from "axios";
import { onMounted, ref, watch } from "vue";
import { Modal } from "bootstrap";
import { usePaginatedList } from "@/composables/usePaginatedList.js";
import { useTableFilters } from "@/composables/useTableFilters.js";

import Pagination from "@/components/Pagination.vue";
import StageForm from "@/components/StageForm.vue";
import { PAGE_SIZE_STAGES } from "@/constants.js";

const props = defineProps({
  projectId: { type: [String, Number], required: true },
});

const stats = ref(null);

const formatDate = (val) => (val ? new Date(val).toLocaleDateString("ru-RU") : "—");
const formatCost = (val) =>
  val != null ? `${Number(val).toLocaleString("ru-RU", { minimumFractionDigits: 2 })} ₽` : "0,00 ₽";

const {
  items: stages,
  total,
  page,
  totalPages,
  fetchList: fetchStages,
  stepBackIfLastRemoved,
} = usePaginatedList({
  url: "/api/stages/",
  pageSize: PAGE_SIZE_STAGES,
  params: () => ({
    project: props.projectId,
    ...cleanParams(),
  }),
});

async function fetchStats() {
  const { data } = await axios.get("/api/stages/stats/", {
    params: { project: props.projectId, ...cleanParams() },
  });
  stats.value = data;
}

const reload = () => Promise.all([fetchStages(), fetchStats()]);

const { filters, cleanParams, resetFilters } = useTableFilters(
  () => ({
    stage_number: "",
    title__icontains: "",
    executor_deadline__lte: "",
    customer_deadline__lte: "",
  }),
  { page, fetchList: reload }
);



watch(page, fetchStages);

const addModalEl = ref(null);
let addModal = null;

const emptyStage = (nextNumber = 1) => ({
  stage_number: nextNumber,
  title: "",
  executor_deadline: "",
  customer_deadline: "",
  result: "",
  material_result: "",
});
const newStage = ref(emptyStage());

async function openAddModal() {
  const { data } = await axios.get("/api/stages/next-number/", {
    params: { project: props.projectId },
  });
  newStage.value = emptyStage(data.next_number);
  addModal.show();
}

async function onStageAdd(payload) {
  await axios.post("/api/stages/", {
    ...payload,
    project: props.projectId,
  });
  addModal.hide();
  await reload();
}

async function onStageRemove(stage) {
  if (!confirm(`Удалить этап №${stage.stage_number} «${stage.title}» вместе с задачами?`)) return;
  await axios.delete(`/api/stages/${stage.id}/`);
  stepBackIfLastRemoved();
  await fetchStats()
}

onMounted(async () => {
  addModal = new Modal(addModalEl.value);
  await reload();
});
</script>

<template>
  <div class="mt-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h2 class="h5 mb-0">Этапы проекта ({{ total }})</h2>
      <button class="btn btn-primary btn-sm" @click="openAddModal">
        Добавить этап
      </button>
    </div>

     <div v-if="stats" class="row g-2 mb-3">
      <div class="col-6 col-md-3">
        <div class="card card-body py-2 px-3">
          <div class="text-body-secondary small">Всего этапов</div>
          <div class="fw-semibold">{{ stats.count }}</div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card card-body py-2 px-3">
          <div class="text-body-secondary small">Стоимость этапов</div>
          <div class="fw-semibold">{{ formatCost(stats.total_cost) }}</div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card card-body py-2 px-3">
          <div class="text-body-secondary small">Ближайший срок сдачи</div>
          <div class="fw-semibold">{{ formatDate(stats.nearest_deadline) }}</div>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card card-body py-2 px-3">
          <div class="text-body-secondary small">Крайний срок приёмки</div>
          <div class="fw-semibold">{{ formatDate(stats.latest_deadline) }}</div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th class="text-nowrap" style="width: 85px">№</th>
              <th>Название этапа</th>
              <th class="text-nowrap" style="width: 175px">Срок выполнения</th>
              <th class="text-nowrap" style="width: 175px">Срок приёмки</th>
              <th style="width: 90px"></th>
            </tr>
            <tr>
              <th>
                <input
                  v-model="filters.stage_number"
                  type="number"
                  min="1"
                  class="form-control form-control-sm"
                  placeholder="№"
                />
              </th>
              <th>
                <input
                  v-model.trim="filters.title__icontains"
                  type="text"
                  class="form-control form-control-sm"
                  placeholder="Поиск по названию..."
                />
              </th>
              <th>
                <input
                  v-model="filters.executor_deadline__lte"
                  type="date"
                  class="form-control form-control-sm"
                  title="Срок выполнения до"
                />
              </th>
              <th>
                <input
                  v-model="filters.customer_deadline__lte"
                  type="date"
                  class="form-control form-control-sm"
                  title="Срок приёмки до"
                />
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
              v-for="stage in stages"
              :key="stage.id"
              class="stage-row position-relative"
            >
              <td class="fw-semibold">{{ stage.stage_number }}</td>
              <td class="fw-semibold" style="max-width: 300px">
                <div class="text-break" :title="stage.title">
                  <router-link
                    :to="`/stages/${stage.id}`"
                    class="stretched-link text-decoration-none text-reset"
                  >
                    {{ stage.title }}
                  </router-link>
                </div>
              </td>
              <td class="text-nowrap">{{ formatDate(stage.executor_deadline) }}</td>
              <td class="text-nowrap">{{ formatDate(stage.customer_deadline) }}</td>
              <td class="text-end text-nowrap">
                <button
                  class="btn btn-sm btn-outline-danger position-relative z-2"
                  @click="onStageRemove(stage)"
                >
                  Удалить
                </button>
              </td>
            </tr>
            <tr v-if="!stages.length">
              <td colspan="5" class="text-center text-body-secondary py-4">
                Этапов не найдено.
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
            <h3 class="modal-title fs-5">Новый этап</h3>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <StageForm
              :initial="newStage"
              submit-label="Добавить этап"
              @submit="onStageAdd"
              @cancel="addModal.hide()"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.stage-row {
  cursor: pointer;
}
</style>
