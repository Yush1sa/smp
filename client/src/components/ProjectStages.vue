<script setup>
import axios from "axios";
import { onMounted, ref, watch } from "vue";
import { useRouter } from "vue-router";
import { Modal } from "bootstrap";
import { usePaginatedList } from "@/composables/usePaginatedList.js";

import Pagination from "@/components/Pagination.vue";
import StageForm from "@/components/StageForm.vue";
import {useActions} from "@/composables/useActions.js";
import {PAGE_SIZE_STAGES} from "@/constants.js";

const router = useRouter();

const { items: stages, total, loading, page, totalPages,
  fetchList: fetchStages, stepBackIfLastRemoved } =
  usePaginatedList({ url: "/api/stages/", pageSize: PAGE_SIZE_STAGES,
    params: () => ({ project: props.projectId }) });

const props = defineProps({
  projectId: { type: [String, Number], required: true },
});

const emptyStage = () => ({
  stage_number: stages.value.length
    ? Math.max(...stages.value.map((s) => s.stage_number)) + 1
    : 1,
  title: "",
  executor_deadline: "",
  customer_deadline: "",
  result: "",
  material_result: "",
});

const addModalEl = ref(null);
let addModal = null;


const newStage = ref(emptyStage());
const formatDate = (val) => (val ? new Date(val).toLocaleDateString("ru-RU") : "—");


function openAddModal() {
  newStage.value = emptyStage();
  addModal.show();
}

const { handleAction } = useActions(fetchStages)

async function onStageAdd(payload) {
  await handleAction(async () => {
    await axios.post("/api/stages/", {
      ...payload,
      project: props.projectId,
    });
    addModal.hide();
  }, "Этап добавлен");
}

async function onStageRemove(stage) {
  if (!confirm(`Удалить этап №${stage.stage_number} «${stage.title}» вместе с задачами?`)) return;

  await handleAction(async () => {
    await axios.delete(`/api/stages/${stage.id}/`);
    stepBackIfLastRemoved()
  }, "Этап удалён");
}

watch(page, fetchStages);

onMounted(async () => {
  addModal = new Modal(addModalEl.value);
  await fetchStages();
});
</script>

<template>
  <div class="mt-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <div>
        <h2 class="h5 mb-0">Этапы проекта ({{ total }})</h2>
      </div>
      <button class="btn btn-primary btn-sm" @click="openAddModal">
        Добавить этап
      </button>
    </div>

    <div class="card">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th class="text-nowrap" style="width: 70px">№</th>
              <th>Название этапа</th>
              <th class="text-nowrap">Срок выполнения</th>
              <th class="text-nowrap">Срок приёмки</th>
              <th></th>
            </tr>
          </thead>
          <tbody :class="{ 'opacity-50': loading }">
            <tr
              v-for="stage in stages"
              :key="stage.id"
              class="stage-row"
              @click="router.push(`/stages/${stage.id}`)"
            >
              <td class="fw-semibold">{{ stage.stage_number }}</td>
              <td class="fw-semibold" style="max-width: 300px">
                <div class="text-break" :title="stage.title">
                  {{ stage.title }}
                </div>
              </td>
              <td class="text-nowrap">{{ formatDate(stage.executor_deadline) }}</td>
              <td class="text-nowrap">{{ formatDate(stage.customer_deadline) }}</td>
              <td class="text-end text-nowrap">
                <button
                  class="btn btn-sm btn-outline-danger"
                  @click.stop="onStageRemove(stage)"
                >
                  Удалить
                </button>
              </td>
            </tr>
            <tr v-if="!stages.length && !loading">
              <td colspan="5" class="text-center text-body-secondary py-4">
                Этапов пока нет. Нажмите «Добавить этап», чтобы создать первый.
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
.stage-row { cursor: pointer; }
</style>