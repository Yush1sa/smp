<script setup>
import { ref } from 'vue'

// Демо-данные, чтобы страница не выглядела пустой
const stats = ref([
  { id: 1, title: 'Активные пользователи', value: '1,248', icon: 'bi-people', color: 'text-primary' },
  { id: 2, title: 'Запросы сегодня', value: '45,820', icon: 'bi-lightning', color: 'text-warning' },
  { id: 3, title: 'Статус сервера', value: 'Стабилен', icon: 'bi-check-circle', color: 'text-success' }
])
</script>

<template>
  <div class="container-fluid py-5 bg-light min-vh-100">
    <div class="container">
      
      <!-- Приветственная карточка -->
      <div class="p-5 mb-4 bg-white rounded-3 shadow-sm border">
        <div class="container-fluid py-2">
          <h1 class="display-5 fw-bold text-dark mb-3">Добро пожаловать в систему! 👋</h1>
          <p class="col-md-8 fs-5 text-secondary">
            Вы успешно авторизовались. Это главная страница вашего приложения. Сейчас она находится в режиме разработки, но вы уже можете управлять компонентами и просматривать базовую статистику.
          </p>
          <hr class="my-4">
          <div class="d-flex gap-2">
            <button class="btn btn-primary px-4 py-2" type="button">Документация</button>
            <button class="btn btn-outline-secondary px-4 py-2" type="button">Настройки профиля</button>
          </div>
        </div>
      </div>

      <!-- Блок с быстрыми карточками статистики -->
      <div class="row g-4 mb-4">
        <div v-for="stat in stats" :key="stat.id" class="col-md-4">
          <div class="card h-100 shadow-sm border border-light-subtle">
            <div class="card-body d-flex align-items-center justify-content-between p-4">
              <div>
                <h6 class="card-subtitle mb-2 text-uppercase text-secondary fw-semibold fs-7">{{ stat.title }}</h6>
                <h3 class="card-title mb-0 fw-bold text-dark">{{ stat.value }}</h3>
              </div>
              <div class="fs-1" :class="stat.color">
                <!-- Временные заглушки для иконок (или будут работать, если подключен bootstrap-icons) -->
                📊
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Секция с заглушкой для будущих графиков или таблиц -->
      <div class="card shadow-sm border">
        <div class="card-header bg-white border-bottom py-3">
          <h5 class="mb-0 fw-bold">Последние системные события</h5>
        </div>
        <div class="card-body py-5 text-center text-secondary">
          <div class="mb-3 fs-2">⚙️</div>
          <h6>Здесь будет отображаться лог активности или графики</h6>
          <p class="small text-muted mb-0">Подключите Django API, чтобы выводить реальные данные из базы.</p>
        </div>
      </div>

    </div>
  </div>
</template>

<style scoped>
.fs-7 {
  font-size: 0.75rem;
}
</style>
