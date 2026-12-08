<script setup>
import { onMounted, onUnmounted, ref} from "vue";
import { storeToRefs } from "pinia";
import useProfileStore from "@/stores/profileStore.js";
import TotpModal from "@/components/TotpModal.vue";
import {useRouter} from "vue-router";

const profileStore = useProfileStore();
const { isAuthenticated, userName , isTotpActive} = storeToRefs(profileStore);

const router = useRouter();
const totpModal = ref(null);

const openTotp = () => {
  isTotpActive.value = false;
  totpModal.value?.open("verify");
};

onMounted(() => {
  window.addEventListener("totp-required", openTotp);
});

onUnmounted(() => {
  window.removeEventListener("totp-required", openTotp);
});

async function onLogoutButtonClick() {
  await profileStore.logout();
  router.push('/login')
}

</script>

<template>
  <nav class="navbar sticky-top navbar-expand-sm bg-body-tertiary">
    <div class="container-fluid">
      <router-link class="navbar-brand" to="/">SMP</router-link>
      <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#navbarNav"
        aria-controls="navbarNav"
        aria-expanded="false"
        aria-label="Toggle navigation"
      >
        <span class="navbar-toggler-icon"></span>
      </button>

      <div class="collapse navbar-collapse w-100 justify-content-between" id="navbarNav">
        <ul class="navbar-nav">
          <li class="nav-item">
            <router-link class="nav-link" to="/">Главная</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/projects">Проекты</router-link>
          </li>
          <li class="nav-item">
            <a class="nav-link" href="/admin">Админ панель</a>
          </li>
        </ul>

        <div v-if="isAuthenticated" class="d-flex align-items-center gap-2">
          <span class="small text-body-secondary">
            Авторизован: <strong>{{ userName }}</strong>
          </span>

          <button
            type="button"
            class="btn btn-sm"
            :class="isTotpActive ? 'btn-outline-success' : 'btn-outline-warning'"
            @click="openTotp"
          >
            {{ isTotpActive ? "2FA активна" : "2FA (TOTP)" }}
          </button>

          <button
            type="button"
            class="btn btn-outline-danger btn-sm"
            @click="onLogoutButtonClick"
          >
            Выйти
          </button>
        </div>

        <div v-else>
          <router-link class="btn btn-primary btn-sm" to="/login">Войти</router-link>
        </div>
      </div>
    </div>
  </nav>

  <TotpModal ref="totpModal" @verified="isTotpActive = true" />
</template>