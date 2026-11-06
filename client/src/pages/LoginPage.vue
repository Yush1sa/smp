<script setup>
import {ref} from 'vue'
import useProfileStore from "@/stores/profileStore.js";
import {storeToRefs} from "pinia";
import {useRouter} from "vue-router";
import {toast} from "vue3-toastify"

const profileStore = useProfileStore();
const router = useRouter();


const {
    isAuthenticated,
    userName
} = storeToRefs(profileStore);


const username = ref('')
const password = ref('')


async function onLoginClick() {
  try {
    await profileStore.login(username.value, password.value)
    toast.success('Вы успешно вошли в систему!', {
            autoClose: 2000,
            position: 'top-center'
    });

    router.push('/')
  } catch (error) {
    console.error('Ошибка авторизации:', error)
    toast.error('Неверный логин или пароль!', {
            autoClose: 3000,
            position: 'top-center',
            theme: 'colored'
    });
  }
}

</script>

<template>
  <div class="d-flex justify-content-center p-4">
    <form style="width: 350px" @submit.prevent.stop="onLoginClick()">
      <div class="mb-3">
        <label for="exampleInputEmail1" class="form-label">Логин</label>
        <input v-model="username" required type="text" class="form-control">
      </div>
      <div class="mb-3">
        <label for="exampleInputPassword1" class="form-label">Пароль</label>
        <input v-model="password" required type="password" class="form-control">
      </div>
    <button type="submit" class="btn btn-primary">Вход</button>
    </form>
  </div>
</template>

<style scoped>

</style>