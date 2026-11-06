<script setup>
import axios from "axios";
import {onBeforeMount, ref} from "vue";

const projects = ref([]);
const projectToAdd = ref({});
const projectToEdit = ref({})

const users = ref([]);

async function fetchProjects() {
  const r = await axios.get("/api/projects/");
  projects.value = r.data;
}

async function fetchUsers() {
  const r = await axios.get("/api/users/");
  users.value = r.data;
}

async function onLoadClick() {
  await fetchProjects();
}

async function onProjectAdd() {
  await axios.post("/api/projects/", projectToAdd.value);
  projectToAdd.value = {};
  await fetchProjects();
}

async function onRemoveClick(project) {
  await axios.delete(`/api/projects/${project.id}/`)
  await fetchProjects()
}

async function onProjectEditClick(project) {
  projectToEdit.value = {...project};
}

async function onUpdateProject() {
  await axios.put(`/api/projects/${projectToEdit.value.id}/`,
      { ...projectToEdit.value });
  await fetchProjects();
}

onBeforeMount(async () => {
  await fetchProjects();
  await fetchUsers();
});
</script>

<template>
  <div class="container py-3">
    <div class="row g-4">
      <div class="col-lg-5">
        <div class="d-flex justify-content-between align-items-center mb-2">
          <h6 class="mb-0">Проекты</h6>
          <button class="btn btn-sm btn-outline-primary" @click="onLoadClick()">
            Загрузить
          </button>
        </div>
        <div v-for="item in projects"
             class="d-flex justify-content-between align-items-center border-bottom py-1">
          <div>{{ item.title }}</div>
          <div class="d-flex justify-content-between align-items-center">
            <div class="p-2">
              <button
                  class="btn btn-success"
                  @click="onProjectEditClick(item)"
                  data-bs-toggle="modal"
                  data-bs-target="#editProjectModal"
              >
                <i class="bi bi-pen-fill">Изм.</i>
              </button>
            </div>
            <div class="p-2">
              <button class="btn btn-danger" @click="onRemoveClick(item)">
                <i class="bi bi-x">-</i>
              </button>
            </div>
          </div>
        </div>
        <div v-if="!projects.length" class="text-muted small">Проектов пока нет</div>
      </div>


      <div class="col-lg-7">
        <h6 class="mb-3">Новый проект</h6>
        <form @submit.prevent.stop="onProjectAdd">
          <div class="form-floating mb-3">
            <input type="text" class="form-control" id="p_title"
                   v-model="projectToAdd.title" placeholder="Название проекта" required/>
            <label for="p_title">Название проекта</label>
          </div>

          <div class="row g-3 mb-3">
            <div class="col-md-6">
              <div class="form-floating">
                <input type="date" class="form-control" id="p_dbeg"
                       v-model="projectToAdd.dbeg" placeholder="Дата начала" required/>
                <label for="p_dbeg">Дата начала</label>
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-floating">
                <input type="date" class="form-control" id="p_dend"
                       v-model="projectToAdd.dend" placeholder="Дата конца" required/>
                <label for="p_dend">Дата конца</label>
              </div>
            </div>
          </div>

          <div class="row g-3 mb-3">
            <div class="col-md-6">
              <div class="form-floating">
                <select class="form-select" id="p_manager"
                        v-model="projectToAdd.manager" required>
                  <option value="" disabled>Выберите менеджера...</option>
                  <option v-for="u in users" :key="u.id" :value="u.id">
                    {{ u.username }}
                  </option>
                </select>
                <label for="p_manager">Менеджер</label>
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-floating">
                <select class="form-select" id="p_customer"
                        v-model="projectToAdd.customer" required>
                  <option value="" disabled>Выберите заказчика...</option>
                  <option v-for="u in users" :key="u.id" :value="u.id">
                    {{ u.username }}
                  </option>
                </select>
                <label for="p_customer">Заказчик</label>
              </div>
            </div>
          </div>

          <div class="row g-3 mb-3">
            <div class="col-md-3">
              <div class="form-floating">
                <input type="number" class="form-control" id="p_structure"
                       v-model.number="projectToAdd.structure_code" placeholder="Код структуры" required/>
                <label for="p_structure">Код структуры</label>
              </div>
            </div>
            <div class="col-md-3">
              <div class="form-floating">
                <input type="number" class="form-control" id="p_kosgu"
                       v-model.number="projectToAdd.kosgu" placeholder="КОСГУ" required/>
                <label for="p_kosgu">КОСГУ</label>
              </div>
            </div>
            <div class="col-md-3">
              <div class="form-floating">
                <input type="number" class="form-control" id="p_kps"
                       v-model.number="projectToAdd.kps" placeholder="КПС" required/>
                <label for="p_kps">КПС</label>
              </div>
            </div>
            <div class="col-md-3">
              <div class="form-floating">
                <input type="number" class="form-control" id="p_summ"
                       v-model.number="projectToAdd.summ_application" placeholder="Сводная заявка" required/>
                <label for="p_summ">Сводная заявка</label>
              </div>
            </div>
          </div>

          <div class="row g-3 mb-4">
            <div class="col-md-6">
              <div class="form-floating">
                <input type="text" class="form-control" id="p_funding"
                       v-model="projectToAdd.funding_article" placeholder="Статья финансирования" required/>
                <label for="p_funding">Статья финансирования</label>
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-floating">
                <input type="text" class="form-control" id="p_reflect"
                       v-model="projectToAdd.reflect_method" placeholder="Способ отражения" required/>
                <label for="p_reflect">Способ отражения</label>
              </div>
            </div>
          </div>

          <div class="text-end">
            <button class="btn btn-primary">Добавить проект</button>
          </div>
        </form>
      </div>
    </div>
  </div>


  <div class="modal fade" id="editProjectModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5" id="exampleModalLabel">
            редактировать
          </h1>
          <button
            type="button"
            class="btn-close"
            data-bs-dismiss="modal"
            aria-label="Close"
          ></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-3">
            <input type="text" class="form-control" id="p_title"
                   v-model="projectToEdit.title" placeholder="Название проекта" required/>
            <label for="p_title">Название проекта</label>
          </div>

          <div class="row g-3 mb-3">
            <div class="col-md-6">
              <div class="form-floating">
                <input type="date" class="form-control" id="p_dbeg"
                       v-model="projectToEdit.dbeg" placeholder="Дата начала" required/>
                <label for="p_dbeg">Дата начала</label>
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-floating">
                <input type="date" class="form-control" id="p_dend"
                       v-model="projectToEdit.dend" placeholder="Дата конца" required/>
                <label for="p_dend">Дата конца</label>
              </div>
            </div>
          </div>

          <div class="row g-3 mb-3">
            <div class="col-md-6">
              <div class="form-floating">
                <select class="form-select" id="p_manager"
                        v-model="projectToEdit.manager" required>
                  <option value="" disabled>Выберите менеджера...</option>
                  <option v-for="u in users" :key="u.id" :value="u.id">
                    {{ u.username }}
                  </option>
                </select>
                <label for="p_manager">Менеджер</label>
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-floating">
                <select class="form-select" id="p_customer"
                        v-model="projectToEdit.customer" required>
                  <option value="" disabled>Выберите заказчика...</option>
                  <option v-for="u in users" :key="u.id" :value="u.id">
                    {{ u.username }}
                  </option>
                </select>
                <label for="p_customer">Заказчик</label>
              </div>
            </div>
          </div>

          <div class="row g-3 mb-3">
            <div class="col-md-3">
              <div class="form-floating">
                <input type="number" class="form-control" id="p_structure"
                       v-model.number="projectToEdit.structure_code" placeholder="Код структуры" required/>
                <label for="p_structure">Код структуры</label>
              </div>
            </div>
            <div class="col-md-3">
              <div class="form-floating">
                <input type="number" class="form-control" id="p_kosgu"
                       v-model.number="projectToEdit.kosgu" placeholder="КОСГУ" required/>
                <label for="p_kosgu">КОСГУ</label>
              </div>
            </div>
            <div class="col-md-3">
              <div class="form-floating">
                <input type="number" class="form-control" id="p_kps"
                       v-model.number="projectToEdit.kps" placeholder="КПС" required/>
                <label for="p_kps">КПС</label>
              </div>
            </div>
            <div class="col-md-3">
              <div class="form-floating">
                <input type="number" class="form-control" id="p_summ"
                       v-model.number="projectToEdit.summ_application" placeholder="Сводная заявка" required/>
                <label for="p_summ">Сводная заявка</label>
              </div>
            </div>
          </div>

          <div class="row g-3 mb-4">
            <div class="col-md-6">
              <div class="form-floating">
                <input type="text" class="form-control" id="p_funding"
                       v-model="projectToEdit.funding_article" placeholder="Статья финансирования" required/>
                <label for="p_funding">Статья финансирования</label>
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-floating">
                <input type="text" class="form-control" id="p_reflect"
                       v-model="projectToEdit.reflect_method" placeholder="Способ отражения" required/>
                <label for="p_reflect">Способ отражения</label>
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button
            type="button"
            class="btn btn-secondary"
            data-bs-dismiss="modal"
          >
            Close
          </button>
          <button
            data-bs-dismiss="modal"
            type="button"
            class="btn btn-primary"
            @click="onUpdateProject()"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
</div>
</template>

<style scoped>
</style>