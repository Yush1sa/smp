import { createApp } from 'vue'
import { createPinia } from 'pinia'
import "bootstrap/dist/css/bootstrap.css";
import "bootstrap/dist/js/bootstrap.js";
import 'vue3-toastify/dist/index.css';

import App from './App.vue'
import router from './router'
import axios from "axios";
import {waitForTotp} from "@/utils/totpWaiter.js";

const app = createApp(App)

app.use(createPinia())
app.use(router)

axios.interceptors.response.use(
  (response) => response,
  async (error) => {
      const originalRequest = error.config

      if (error.response?.status === 403 && !originalRequest._retry) {
          originalRequest._retry = true;
          await waitForTotp();
          return axios(originalRequest)
      }
      return Promise.reject(error)
  }
);

app.mount('#app')
