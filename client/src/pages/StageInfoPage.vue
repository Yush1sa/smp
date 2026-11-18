<script setup>
import axios from "axios";
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { toast } from "vue3-toastify";
import { errorText } from "@/utils/errors.js";

import StageForm from "@/components/StageForm.vue";

const route = useRoute();

const stage = ref(null);
const isEditing = ref(false);

const stageId = computed(() => route.params.id);
const project = ref(null);
const formatDate = (val) => val ? new Date(val).toLocaleDateString("ru-RU") : "—";


async function fetchStage() {
  const { data } = await axios.get(`/api/stages/${stageId.value}/`);
  stage.value = data;
  await fetchProject()
}

async function fetchProject(){
  const { data } = await axios.get(`/api/projects/${stage.value.project}/`);
  project.value = data
}

async function onStageUpdate(formData) {
  try {
    const { data } = await axios.patch(`/api/stages/${stageId.value}/`, formData);
    stage.value = data;
    isEditing.value = false;
    toast.success("Изменения сохранены", { autoClose: 2000, position: "top-center" });
  } catch (error) {
    toast.error(errorText(error), {autoClose: 2000, position: "top-center"});
  }
}

onMounted(async () => {
  await fetchStage();
});

</script>

<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <router-link :to="`/projects/${stage?.project}`" class="btn btn-outline-secondary btn-sm">
        ← К проекту
      </router-link>

      <div v-if="stage && !isEditing" class="d-flex gap-2">
        <button class="btn btn-primary btn-sm" @click="isEditing = true">
          Редактировать
        </button>
      </div>
    </div>

    <div v-if="stage" class="card">
      <div class="card-header bg-light py-3">
        <h1 class="h5 mb-0">
          {{ isEditing ? "Редактирование проекта" : stage.title }}
        </h1>
      </div>

      <div class="card-body">
        <StageForm
          v-if="isEditing"
          :initial="stage"
          submit-label="Сохранить изменения"
          @submit="onStageUpdate"
          @cancel="isEditing = false"
        />


        <div v-else class="row g-3">
          <div class="col-md-12">
            <div class="text-body-secondary small">В проекте</div>
            <div class="fw-semibold">{{ project?.title }}</div>
          </div>

          <div class="col-md-6">
            <div class="text-body-secondary small">Срок сдачи</div>
            <div class="fw-semibold">{{ formatDate(stage.executor_deadline) }}</div>
          </div>

          <div class="col-md-3">
            <div class="text-body-secondary small">Срок приёмки</div>
            <div class="fw-semibold">{{ formatDate(stage.customer_deadline) }}</div>
          </div>

          <hr class="my-2 text-body-tertiary" />
          <div class="col-6 col-md-3">
            <div class="text-body-secondary small">Результаты</div>
            <div>{{ stage.results}}</div>
          </div>

          <div class="col-md-6">
            <div class="text-body-secondary small">Материальные результаты</div>
            <div>{{ stage.material_result }}</div>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>
