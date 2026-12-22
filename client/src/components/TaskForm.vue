<script setup>
import {ref, watch} from "vue";

const props = defineProps({
  initial: {type: Object, default: () => ({})},
  users: {type: Array, default: () => []},
  submitLabel: {type: String, default: "Сохранить"},
});
const emit = defineEmits(["submit", "cancel"]);

const form = ref({...props.initial});

watch(
    () => props.initial,
    (value) => {
      form.value = {...value};
    }
);

function onSubmit() {
  emit("submit", {...form.value});
}
</script>

<template>
  <form @submit.prevent="onSubmit">
    <div class="row g-3 mb-3">
      <div class="col-md-3">
        <div class="form-floating">
          <input
              v-model.number="form.task_number"
              type="number"
              min="1"
              class="form-control"
              placeholder="Номер задачи"
              required
          />
          <label>Номер задачи</label>
        </div>
      </div>

      <div class="col-md-5">
        <div class="form-floating">
          <select v-model="form.executor" class="form-select">
            <option :value="null">— Не назначен —</option>
            <option v-for="u in users" :key="u.id" :value="u.id">
              {{ u.full_name }}
            </option>
          </select>
          <label>Исполнитель</label>
        </div>
      </div>

      <div class="col-md-4">
        <div class="form-floating">
          <input
              v-model="form.cost"
              type="number"
              step="0.01"
              min="0"
              class="form-control"
              placeholder="Стоимость"
              required
          />
          <label>Стоимость (₽)</label>
        </div>
      </div>
    </div>

    <div class="form-floating mb-4">
      <textarea
          v-model="form.description"
          class="form-control"
          placeholder="Содержание задачи"
          style="height: 200px"
          required
      ></textarea>
      <label>Содержание задачи</label>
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
