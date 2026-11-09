<script setup>
import { ref, watch, useId } from "vue";

const props = defineProps({
  initial: { type: Object, default: () => ({}) },
  users: { type: Array, default: () => [] },
  submitLabel: { type: String, default: "Сохранить" },
});
const emit = defineEmits(["submit", "cancel"]);

const uid = useId();
const form = ref({ ...props.initial });

watch(() => props.initial, (value) => {
  form.value = { ...value };
});

function onSubmit() {
  emit("submit", { ...form.value });
}
</script>

<template>
  <form @submit.prevent="onSubmit">
    <div class="form-floating mb-3">
      <input :id="`${uid}-title`" v-model="form.title" type="text"
             class="form-control" placeholder="Название проекта" required />
      <label :for="`${uid}-title`">Название проекта</label>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-md-6">
        <div class="form-floating">
          <input :id="`${uid}-dbeg`" v-model="form.dbeg" type="date"
                 class="form-control" placeholder="Дата начала" required />
          <label :for="`${uid}-dbeg`">Дата начала</label>
        </div>
      </div>
      <div class="col-md-6">
        <div class="form-floating">
          <input :id="`${uid}-dend`" v-model="form.dend" type="date"
                 class="form-control" placeholder="Дата окончания" required />
          <label :for="`${uid}-dend`">Дата окончания</label>
        </div>
      </div>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-md-6">
        <div class="form-floating">
          <select :id="`${uid}-manager`" v-model="form.manager"
                  class="form-select" required>
            <option :value="undefined" disabled>Выберите менеджера</option>
            <option v-for="u in users" :key="u.id" :value="u.id">{{ u.username }}</option>
          </select>
          <label :for="`${uid}-manager`">Менеджер</label>
        </div>
      </div>
      <div class="col-md-6">
        <div class="form-floating">
          <select :id="`${uid}-customer`" v-model="form.customer"
                  class="form-select" required>
            <option :value="undefined" disabled>Выберите заказчика</option>
            <option v-for="u in users" :key="u.id" :value="u.id">{{ u.username }}</option>
          </select>
          <label :for="`${uid}-customer`">Заказчик</label>
        </div>
      </div>
    </div>

    <div class="row g-3 mb-3">
      <div class="col-6 col-md-3">
        <div class="form-floating">
          <input :id="`${uid}-structure`" v-model.number="form.structure_code" type="number"
                 class="form-control" placeholder="Код структуры" required />
          <label :for="`${uid}-structure`">Код структуры</label>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="form-floating">
          <input :id="`${uid}-kosgu`" v-model.number="form.kosgu" type="number"
                 class="form-control" placeholder="КОСГУ" required />
          <label :for="`${uid}-kosgu`">КОСГУ</label>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="form-floating">
          <input :id="`${uid}-kps`" v-model.number="form.kps" type="number"
                 class="form-control" placeholder="КПС" required />
          <label :for="`${uid}-kps`">КПС</label>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="form-floating">
          <input :id="`${uid}-summ`" v-model.number="form.summ_application" type="number"
                 class="form-control" placeholder="Сводная заявка" required />
          <label :for="`${uid}-summ`">Сводная заявка</label>
        </div>
      </div>
    </div>

    <div class="row g-3 mb-4">
      <div class="col-md-6">
        <div class="form-floating">
          <input :id="`${uid}-funding`" v-model="form.funding_article" type="text"
                 class="form-control" placeholder="Статья финансирования" required />
          <label :for="`${uid}-funding`">Статья финансирования</label>
        </div>
      </div>
      <div class="col-md-6">
        <div class="form-floating">
          <input :id="`${uid}-reflect`" v-model="form.reflect_method" type="text"
                 class="form-control" placeholder="Способ отражения" required />
          <label :for="`${uid}-reflect`">Способ отражения</label>
        </div>
      </div>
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