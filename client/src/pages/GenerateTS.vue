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

async function fetchProjectExecutors() {
  const { data } = await axios.get("/api/projects/executors/", {
    params: { project: projectId },
  });
  projectExecutors.value = data;
}

watch(executorId, async (id) => {
  paidStages.value = [];
  projectStages.value = id
    ? (await axios.get("/api/projects/stages/", { params: { project: projectId, executor: id } })).data
    : [];
});

onMounted(fetchProjectExecutors);

async function generate() {
  if (!executorId.value || !paidStages.value.length) return;

  const { data } = await axios.post(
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

  const username = projectExecutors.value.find((u) => u.id === executorId.value)?.username || "unknown";
  const stamp = new Date().toISOString().slice(0, 16).replace("T", "_").replace(":", "-");

  const url = URL.createObjectURL(data);
  Object.assign(document.createElement("a"), {
    href: url,
    download: `Ts_${projectId}_${username}_${stamp}.docx`,
  }).click();
  URL.revokeObjectURL(url);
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
            :disabled="!executorId"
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
              Должность Руководителя работ от Заказчика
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
          :disabled="!executorId || paidStages.length === 0"
          @click="generate"
        >
          Сформировать ТЗ
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>