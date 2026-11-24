<script setup>
import axios from "axios";
import { computed, onMounted, ref } from "vue";
import { Modal } from "bootstrap";

const props = defineProps({
  stageId: { type: [String, Number], required: true },
  pictures: { type: Array, default: () => [] },
});

const emit = defineEmits(["updated"]);

const fileInput = ref(null);
const isUploading = ref(false);

const albumModalEl = ref(null);
let albumModal = null;
const currentIndex = ref(0);

const currentPicture = computed(() => props.pictures[currentIndex.value] || null);

function openAlbum(index) {
  currentIndex.value = index;
  albumModal.show();
}

function prevPicture() {
  currentIndex.value = (currentIndex.value - 1 + props.pictures.length) % props.pictures.length;
}

function nextPicture() {
  currentIndex.value = (currentIndex.value + 1) % props.pictures.length;
}

async function onFilesSelected(event) {
  const files = Array.from(event.target.files || []);
  if (!files.length) return;

  isUploading.value = true;
  for (const file of files) {
    const formData = new FormData();
    formData.append("stage", props.stageId);
    formData.append("image", file);
    await axios.post("/api/stage-pictures/", formData);
  }
  isUploading.value = false;
  if (fileInput.value) fileInput.value.value = "";
  emit("updated");
}

async function onRemove(pictureId) {
  if (!confirm("Удалить эту фотографию?")) return;

  await axios.delete(`/api/stage-pictures/${pictureId}/`);
  emit("updated");
}

onMounted(() => {
  albumModal = new Modal(albumModalEl.value);
});

defineExpose({ openAlbum });
</script>

<template>
  <div class="card mt-4">
    <div class="card-header d-flex justify-content-between align-items-center">
      <h3 class="h6 mb-0">Альбом этапа ({{ pictures.length }})</h3>

      <input ref="fileInput" type="file" multiple accept="image/*" hidden @change="onFilesSelected" />
      <button class="btn btn-primary btn-sm" :disabled="isUploading" @click="fileInput.click()">
        {{ isUploading ? "Загрузка..." : "Добавить фото" }}
      </button>
    </div>

    <div class="card-body">
      <div v-if="pictures.length" class="row g-3">
        <div v-for="(pic, index) in pictures" :key="pic.id" class="col-6 col-md-3 position-relative">
          <img
            :src="pic.image"
            class="w-100 rounded object-fit-cover"
            style="height: 160px; cursor: pointer"
            @click="openAlbum(index)"
          />
          <button
            class="btn btn-danger btn-sm position-absolute top-0 end-0 me-3 mt-1"
            @click="onRemove(pic.id)"
          >
            ✕
          </button>
        </div>
      </div>

      <p v-else class="text-body-secondary text-center mb-0">Фотографий пока нет</p>
    </div>

    <div ref="albumModalEl" class="modal fade" tabindex="-1">
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Фото {{ currentIndex + 1 }} из {{ pictures.length }}</h5>
            <button class="btn-close" data-bs-dismiss="modal"></button>
          </div>

          <div class="modal-body text-center">
            <img v-if="currentPicture" :src="currentPicture.image" class="w-100 object-fit-contain" style="height: 65vh" />
          </div>

          <div v-if="pictures.length > 1" class="modal-footer justify-content-between">
            <button class="btn btn-outline-secondary" @click="prevPicture">← Назад</button>
            <button class="btn btn-outline-secondary" @click="nextPicture">Вперёд →</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
