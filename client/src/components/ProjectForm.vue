<script setup>
import { ref, watch } from "vue";

const props = defineProps({
  initial: { type: Object, default: () => ({}) },
  users: { type: Array, default: () => [] },
  submitLabel: { type: String, default: "Сохранить" },
});
const emit = defineEmits(["submit", "cancel"]);

const form = ref({ ...props.initial });
const pictureRef = ref(null);
const imageUrl = ref(props.initial.picture || null);

watch(() => props.initial, (value) => {
  form.value = { ...value };
  imageUrl.value = value.picture || null;
});

function onPictureChange() {
  if (pictureRef.value.files.length > 0) {
    imageUrl.value = URL.createObjectURL(pictureRef.value.files[0]);
  }
}

function onSubmit() {
  const formData = new FormData();

  for (const [key, value] of Object.entries(form.value)) {
    if (key !== "picture" && value != null) {
      formData.append(key, value);
    }
  }

  if (pictureRef.value.files.length > 0) {
    formData.append("picture", pictureRef.value.files[0]);
  }

  emit("submit", formData);
}
</script>

<template>
  <form @submit.prevent="onSubmit">
    <div class="form-floating mb-3">
      <input
        v-model="form.title"
        type="text"
        class="form-control"
        placeholder="Название проекта"
        required
      />
      <label>Название проекта</label>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-md-6">
        <div class="form-floating">
          <input
            v-model="form.dbeg"
            type="date"
            class="form-control"
            placeholder="Дата начала"
            required
          />
          <label>Дата начала</label>
        </div>
      </div>
      <div class="col-md-6">
        <div class="form-floating">
          <input
            v-model="form.dend"
            type="date"
            class="form-control"
            placeholder="Дата окончания"
            required
          />
          <label>Дата окончания</label>
        </div>
      </div>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-md-6">
        <div class="form-floating">
          <select v-model="form.manager" class="form-select" required>
            <option :value="undefined" disabled>Выберите менеджера</option>
            <option v-for="u in users" :key="u.id" :value="u.id">
              {{ u.full_name }}
            </option>
          </select>
          <label>Менеджер</label>
        </div>
      </div>
      <div class="col-md-6">
        <div class="form-floating">
          <select v-model="form.customer" class="form-select" required>
            <option :value="undefined" disabled>Выберите заказчика</option>
            <option v-for="u in users" :key="u.id" :value="u.id">{{ u.full_name }}</option>
          </select>
          <label>Заказчик</label>
        </div>
      </div>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-6 col-md-3">
        <div class="form-floating">
          <input
            v-model.number="form.structure_code"
            type="number"
            class="form-control"
            placeholder="Код структуры"
            required
          />
          <label>Код структуры</label>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="form-floating">
          <input
            v-model.number="form.kosgu"
            type="number"
            class="form-control"
            placeholder="КОСГУ"
            required
          />
          <label>КОСГУ</label>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="form-floating">
          <input
            v-model.number="form.kps"
            type="number"
            class="form-control"
            placeholder="КПС"
            required
          />
          <label>КПС</label>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="form-floating">
          <input
            v-model.number="form.summ_application"
            type="number"
            class="form-control"
            placeholder="Сводная заявка"
            required
          />
          <label>Сводная заявка</label>
        </div>
      </div>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-md-6">
        <div class="form-floating">
          <input
            v-model="form.funding_article"
            type="text"
            class="form-control"
            placeholder="Статья финансирования"
            required
          />
          <label>Статья финансирования</label>
        </div>
      </div>
      <div class="col-md-6">
        <div class="form-floating">
          <input
            v-model="form.reflect_method"
            type="text"
            class="form-control"
            placeholder="Способ отражения"
            required
          />
          <label>Способ отражения</label>
        </div>
      </div>
    </div>

    <div class="mb-4">
      <label class="form-label">Изображение проекта</label>
      <input
        ref="pictureRef"
        type="file"
        accept="image/*"
        class="form-control"
        @change="onPictureChange"
      />
      <img
        v-if="imageUrl"
        :src="imageUrl"
        class="mt-2 rounded border object-fit-cover"
        style="max-height: 150px"
      />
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
