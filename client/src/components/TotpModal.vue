<script setup>
import axios from "axios";
import QRCode from "qrcode";
import {onMounted, ref} from "vue";
import {Modal} from "bootstrap";
import {cancelTotp, confirmTotp} from "@/utils/totpWaiter.js";

const emit = defineEmits(["verified"]);

const modalEl = ref(null);
let modal = null;

const activeTab = ref("verify");
const qrDataUrl = ref("");
const code = ref("");
const hint = ref("");

function open(tab = "verify") {
  activeTab.value = tab;
  code.value = "";
  hint.value = "";
  modal.show();
}

async function generateQr() {
  const {data} = await axios.post("/api/profile/refresh-totp/");
  qrDataUrl.value = await QRCode.toDataURL(data.url, {width: 220, margin: 1});
  hint.value = "";
}

async function submitCode() {
  hint.value = "";
  try {
    const {data} = await axios.post("/api/profile/validate-totp/", {
      key: code.value.trim(),
    });

    if (data.status === "ok") {
      emit("verified");
      confirmTotp();
      modal.hide();
    }
  } catch (err) {
    const detail = err.response?.data?.detail;
    if (detail?.includes("Сначала сгенерируйте")) {
      activeTab.value = "setup";
      hint.value = detail;
    } else {
      hint.value = "Неверный код. Попробуйте ещё раз.";
    }
  }
}

onMounted(() => {
  modal = new Modal(modalEl.value);
  modalEl.value.addEventListener("hidden.bs.modal", cancelTotp);
});

defineExpose({open});
</script>

<template>
  <div ref="modalEl" class="modal fade" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-header border-bottom-0 pb-0">
          <h5 class="modal-title">Двойная аутентификация (TOTP)</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>

        <div class="px-3 pt-2 border-bottom">
          <ul class="nav nav-tabs border-bottom-0">
            <li class="nav-item">
              <button
                  type="button"
                  class="nav-link"
                  :class="{ active: activeTab === 'verify' }"
                  @click="activeTab = 'verify'; hint = ''"
              >
                Ввод кода
              </button>
            </li>
            <li class="nav-item">
              <button
                  type="button"
                  class="nav-link"
                  :class="{ active: activeTab === 'setup' }"
                  @click="activeTab = 'setup'; hint = ''"
              >
                Настройка 2FA
              </button>
            </li>
          </ul>
        </div>

        <div class="modal-body">
          <div v-if="hint" class="alert alert-warning py-2 small">{{ hint }}</div>

          <form v-if="activeTab === 'verify'" @submit.prevent="submitCode">
            <p class="small text-body-secondary mb-3">
              Для изменения или удаления записей введите 6-значный код из приложения-аутентификатора.
            </p>
            <div class="input-group">
              <input
                  v-model="code"
                  type="text"
                  inputmode="numeric"
                  maxlength="6"
                  class="form-control form-control-lg text-center font-monospace shadow-none"
                  placeholder="000000"
                  required
              />
              <button type="submit" class="btn btn-primary" :disabled="code.length < 6">
                Подтвердить
              </button>
            </div>
          </form>

          <div v-else class="text-center">
            <p class="small text-body-secondary text-start">
              Сгенерируйте ключ и отсканируйте QR-код в приложении-аутентификаторе, затем введите код на первой вкладке.
            </p>
            <button type="button" class="btn btn-outline-primary btn-sm mb-3" @click="generateQr">
              Сгенерировать QR-код
            </button>
            <div v-if="qrDataUrl">
              <img :src="qrDataUrl" alt="QR-код TOTP" class="border rounded p-2 bg-white"/>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
