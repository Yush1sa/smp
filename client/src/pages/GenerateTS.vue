<script setup>
import axios from "axios";
import { onMounted, ref, watch } from "vue";
import { useRoute } from "vue-router";

const projectId = useRoute().params.id;

const executorId = ref(null);
const paidStages = ref([]);
const contractNumber = ref("");
const customerPosition = ref("");
const managerPosition = ref("");

const projectExecutors = ref([]);
const projectStages = ref([]);
const history = ref([]);

const formatDateTime = (val) =>
  val ? new Date(val).toLocaleString("ru-RU", { dateStyle: "short", timeStyle: "short" }) : "—";

async function fetchProjectExecutors() {
  const { data } = await axios.get("/api/projects/executors/", {
    params: { project: projectId },
  });
  projectExecutors.value = data;
}

async function fetchHistory() {
  const { data } = await axios.get("/api/ts-history/", {
    params: { project: projectId },
  });
  history.value = Array.isArray(data) ? data : data.results;
}

watch(executorId, async (id) => {
  paidStages.value = [];
  projectStages.value = id
    ? (await axios.get("/api/projects/stages/", { params: { project: projectId, executor: id } })).data
    : [];
});

onMounted(() => Promise.all([fetchProjectExecutors(), fetchHistory()]));

async function generate() {
  if (!executorId.value || !paidStages.value.length) return;

  await axios.post("/api/projects/generate-ts/", {
    project: projectId,
    executor_id: executorId.value,
    paid_stage_ids: paidStages.value,
    contract_number: contractNumber.value,
    customer_position: customerPosition.value,
    manager_position: managerPosition.value,
  });

  await fetchHistory();
}

async function removeDoc(doc) {
  if (!confirm(`Удалить сформированное ТЗ от ${formatDateTime(doc.created_at)}?`)) return;
  await axios.delete(`/api/ts-history/${doc.id}/`);
  await fetchHistory();
}
</script>

<template>
  <div class="container py-4">
    <router-link :to="`/projects/${projectId}`" class="btn btn-outline-secondary btn-sm mb-2">
      ← К проекту
    </router-link>

    <!-- Карточка формы формирования ТЗ (остается без изменений) -->
    <div class="card shadow-sm mb-4">
      <div class="card-header bg-white">
        <h5 class="mb-0">Формирование ТЗ</h5>
      </div>

      <div class="card-body">
        <div class="mb-3">
          <label for="ts-executor" class="form-label">Исполнитель</label>
          <select id="ts-executor" v-model="executorId" class="form-select">
            <option :value="null" disabled>— выберите исполнителя —</option>
            <option v-for="u in projectExecutors" :key="u.id" :value="u.id">
              {{ u.full_name }} ({{ u.username }})
            </option>
          </select>
        </div>

        <div class="mb-3">
          <label for="ts-stages" class="form-label">
            Стадии <span class="text-muted fw-normal small">(только те, где участвует исполнитель)</span>
          </label>
          <select
            id="ts-stages"
            v-model="paidStages"
            class="form-select"
            multiple
            size="6"
            :disabled="!executorId"
          >
            <option v-for="s in projectStages" :key="s.id" :value="s.id">
              {{ s.stage_number }}. {{ s.title }}
            </option>
          </select>
          <div v-if="executorId && projectStages.length === 0" class="form-text text-warning">
            У исполнителя нет задач в этом проекте
          </div>
          <div v-else class="form-text">Можно выбрать несколько стадий (Ctrl / Cmd + клик)</div>
        </div>

        <hr />

        <div class="row g-3">
          <div class="col-md-6">
            <label for="ts-contract" class="form-label">Номер договора</label>
            <input id="ts-contract" v-model="contractNumber" type="text" class="form-control" />
          </div>
          <div class="col-md-6">
            <label for="ts-customer-position" class="form-label">Должность заказчика</label>
            <input id="ts-customer-position" v-model="customerPosition" type="text" class="form-control" />
          </div>
          <div class="col-md-6">
            <label for="ts-manager-position" class="form-label">Должность Руководителя работ от Заказчика</label>
            <input id="ts-manager-position" v-model="managerPosition" type="text" class="form-control" />
          </div>
        </div>
      </div>

      <div class="card-footer bg-white d-flex justify-content-end">
        <button
          type="button"
          class="btn btn-primary"
          :disabled="!executorId || paidStages.length === 0"
          @click="generate"
        >
          Сформировать ТЗ
        </button>
      </div>
    </div>

    <!-- История сформированных документов -->
    <div class="card shadow-sm">
      <div class="card-header bg-white">
        <h5 class="mb-0">История сформированных ТЗ ({{ history.length }})</h5>
      </div>
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>Дата</th>
              <th>Исполнитель</th>
              <th>Стадии</th>
              <th>№ Договор</th>
              <th class="text-end">Действия</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="doc in history" :key="doc.id">
              <td class="text-nowrap">{{ formatDateTime(doc.created_at) }}</td>
              <td class="text-nowrap">{{ doc.executor_name }}</td>
              <td>{{ doc.stage_numbers.join(", ") }}</td>
              <td>{{ doc.contract_number || "—" }}</td>
              <td class="text-end text-nowrap">
                <a
                  :href="doc.file"
                  download
                  class="btn btn-sm btn-outline-primary me-1"
                >
                  Скачать
                </a>
                <button
                  type="button"
                  class="btn btn-sm btn-outline-danger"
                  @click="removeDoc(doc)"
                >
                  Удалить
                </button>
              </td>
            </tr>
            <tr v-if="!history.length">
              <td colspan="7" class="text-center text-body-secondary py-4">
                Документы ещё не формировались.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>