<script setup>
import { ref, watch, useId } from "vue";

const props = defineProps({
  initial: { type: Object, default: () => ({}) },
  submitLabel: { type: String, default: "Сохранить" },
});
const emit = defineEmits(["submit", "cancel"]);

const uid = useId();
const form = ref({ ...props.initial });

watch(
  () => props.initial,
  (value) => {
    form.value = { ...value };
  }
);

function onSubmit() {
  emit("submit", { ...form.value });
}
</script>

<template>
  <form @submit.prevent="onSubmit">
    <div class="row g-3 mb-3">
      <div class="col-md-3">
        <div class="form-floating">
          <input
            :id="`${uid}-number`"
            v-model.number="form.stage_number"
            type="number"
            min="1"
            class="form-control"
            placeholder="Номер этапа"
            required
          />
          <label :for="`${uid}-number`">Номер этапа</label>
        </div>
      </div>
      <div class="col-md-9">
        <div class="form-floating">
          <input
            :id="`${uid}-title`"
            v-model="form.title"
            type="text"
            class="form-control"
            placeholder="Название этапа"
            required
          />
          <label :for="`${uid}-title`">Название этапа</label>
        </div>
      </div>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-md-6">
        <div class="form-floating">
          <input
            :id="`${uid}-executor`"
            v-model="form.executor_deadline"
            type="date"
            class="form-control"
            required
          />
          <label :for="`${uid}-executor`">Срок выполнения этапа</label>
        </div>
      </div>
      <div class="col-md-6">
        <div class="form-floating">
          <input
            :id="`${uid}-customer`"
            v-model="form.customer_deadline"
            type="date"
            class="form-control"
            required
          />
          <label :for="`${uid}-customer`">Срок приёмки результата</label>
        </div>
      </div>
    </div>

    <div class="form-floating mb-3">
      <textarea
        :id="`${uid}-result`"
        v-model="form.result"
        class="form-control"
        placeholder="Результат этапа"
        style="height: 90px"
        required
      ></textarea>
      <label :for="`${uid}-result`">Результат этапа</label>
    </div>

    <div class="form-floating mb-4">
      <textarea
        :id="`${uid}-material`"
        v-model="form.material_result"
        class="form-control"
        placeholder="Материальные носители этапа"
        style="height: 90px"
        required
      ></textarea>
      <label :for="`${uid}-material`">Материальные носители этапа</label>
    </div>

    <div class="d-flex justify-content-end gap-2">
      <button type="button" class="btn btn-outline-secondary" @click="emit('cancel')">
        Отмена
      </button>
      <button type="submit" class="btn btn-primary">{{ submitLabel }}</button>
    </div>
  </form>
</template>

<style scoped></style>