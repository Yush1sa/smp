<script setup>
    import axios from "axios";
    import {onBeforeMount, ref} from "vue";

    const stages = ref([]);

    async function fetchProjects() {
    const r = await axios.get("/api/stages/");
    projects.value = r.data;
    }

    async function onLoadClick() {
    await fetchProjects()
    }

    onBeforeMount(async () => {
    await fetchProjects()
    })

</script>

<template>
    <div v-for="item in stages">
      {{ item.title }}
    </div>
    <button @click="onLoadClick()">Загрузить</button>
  


</template>

<style scoped>
</style>