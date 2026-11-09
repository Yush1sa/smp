<script setup>
import { computed } from "vue";

const props = defineProps({
  page: { type: Number, required: true },
  totalPages: { type: Number, required: true },
});

const emit = defineEmits(["update:page"]);

const items = computed(() => {
  const result = [];
  const current = props.page;
  
  for (let n = 1; n <= props.totalPages; n++) {
    if (Math.abs(n - current) <= 2) {
        result.push({ type: "page", n, key: n });
    }
  }
  return result;
});

function onPageClick(n) {
  if (n < 1 || n > props.totalPages || n === props.page) return;
  emit("update:page", n);
}
</script>

<template>
  <nav v-if="totalPages > 1" aria-label="Страницы">
    <ul class="pagination pagination-sm justify-content-center mb-0">
      <li class="page-item" :class="{ disabled: page === 1 }">
        <button class="page-link" @click="onPageClick(page - 1)">Назад</button>
      </li>

      <li v-for="item in items" :key="item.key" 
          class="page-item" :class="{ active: item.n === page }">
        <button class="page-link" @click="onPageClick(item.n)">{{ item.n }}</button>
      </li>

      <li class="page-item" :class="{ disabled: page === totalPages }">
        <button class="page-link" @click="onPageClick(page + 1)">Вперёд</button>
      </li>
    </ul>
  </nav>
</template>
