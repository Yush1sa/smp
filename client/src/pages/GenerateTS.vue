<script setup>
import axios from "axios";
import { onMounted, ref, watch } from "vue";
import {useRoute} from "vue-router";

const route = useRoute();

const executorId = ref(null);
const paidStages = ref([]);
const contractNumber = ref("");
const customerPosition = ref("");
const managerPosition = ref("");

const projectExecutors = ref([]);
const projectStages = ref([]);
const project = ref(null)
const projectId = route.params.id

const loading = ref(false);
const generating = ref(false);


async function fetchProject() {
  const { data } = await axios.get(`/api/projects/${projectId}/`);
  project.value = data;
}

async function fetchProjectExecutors() {
  const { data } = await axios.get("/api/projects/executors/", {
    params: { project: projectId },
  });
  projectExecutors.value = data;
}

async function fetchStagesForExecutor() {
  if (!executorId.value) {
    projectStages.value = [];
    paidStages.value = [];
    return;
  }
  const { data } = await axios.get("/api/projects/stages/", {
      params: { project: projectId, executor: executorId.value },
  });
  projectStages.value = data;
  paidStages.value = [];
}

watch(executorId, fetchStagesForExecutor);

onMounted(async () => {
  await fetchProjectExecutors()
  await fetchProject()
});

async function generate() {
  if (!executorId.value || paidStages.value.length === 0) return;
  generating.value = true;
  try {
    const response = await axios.post(
      "/api/projects/generate-ts/",
      {
        project: projectId,
        executor_id: executorId.value,
        paid_stage_ids: paidStages.value,
        contract_number: contractNumber.value,
        customer_position: customerPosition.value,
        manager_position: managerPosition.value,
      },
      { responseType: "blob" }
    );

    const url = URL.createObjectURL(new Blob([response.data]));
    const a = document.createElement("a");
    a.href = url;
    a.download = `Ts_${projectId}.docx`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  } finally {
    generating.value = false;
  }
}
</script>

<template>
  <div class="container py-4">
    <router-link :to="`/projects/${projectId}`" class="btn btn-outline-secondary btn-sm mb-2">
        ← К проекту
    </router-link>
    <div class="card shadow-sm">
      <div class="card-header bg-white">
        <h5 class="mb-0">Формирование ТЗ</h5>
      </div>

      <div class="card-body">
        <div class="mb-3">
          <label for="ts-executor" class="form-label">Исполнитель</label>
          <select
            id="ts-executor"
            v-model="executorId"
            class="form-select"
          >
            <option :value="null" disabled>— выберите исполнителя —</option>
            <option
              v-for="u in projectExecutors"
              :key="u.id"
              :value="u.id"
            >
              {{ u.full_name }} ({{ u.username }})
            </option>
          </select>
        </div>

        <div class="mb-3">
          <label for="ts-stages" class="form-label">
            Стадии
            <span class="text-muted fw-normal small">
              (только те, где участвует исполнитель)
            </span>
          </label>
          <select
            id="ts-stages"
            v-model="paidStages"
            class="form-select"
            multiple
            size="6"
            :disabled="!executorId || loading"
          >
            <option
              v-for="s in projectStages"
              :key="s.id"
              :value="s.id"
            >
              {{ s.stage_number }}. {{ s.title }}
            </option>
          </select>

          <div
            v-if="executorId && projectStages.length === 0"
            class="form-text text-warning"
          >
            У исполнителя нет задач в этом проекте
          </div>
          <div v-else class="form-text">
            Можно выбрать несколько стадий (Ctrl / Cmd + клик)
          </div>
        </div>

        <hr />

        <div class="row g-3">
          <div class="col-md-6">
            <label for="ts-contract" class="form-label">Номер договора</label>
            <input
              id="ts-contract"
              v-model="contractNumber"
              type="text"
              class="form-control"
            />
          </div>
          <div class="col-md-6">
            <label for="ts-customer-position" class="form-label">
              Должность заказчика
            </label>
            <input
              id="ts-customer-position"
              v-model="customerPosition"
              type="text"
              class="form-control"
            />
          </div>
          <div class="col-md-6">
            <label for="ts-manager-position" class="form-label">
              Должность менеджера
            </label>
            <input
              id="ts-manager-position"
              v-model="managerPosition"
              type="text"
              class="form-control"
            />
          </div>
        </div>
      </div>

      <div class="card-footer bg-white d-flex justify-content-end">
        <button
          type="button"
          class="btn btn-primary"
          :disabled="!executorId || paidStages.length === 0 || generating"
          @click="generate"
        >
          <span
            v-if="generating"
            class="spinner-border spinner-border-sm me-2"
          ></span>
          {{ generating ? "Формирование…" : "Сформировать ТЗ" }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>