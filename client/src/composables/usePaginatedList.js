import {useRoute, useRouter} from "vue-router";
import {computed, ref, watch} from "vue";
import axios from "axios";

export function usePaginatedList({ url, pageSize, params = () => ({}) }) {
    const route = useRoute();
    const router = useRouter();
    const items = ref([]);
    const total = ref(0);

    const page = computed({
        get: () => Number(route.query.page) || 1,
        set: (n) => router.push({query: {...route.query, page: n}}),
    });
    const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)));

    async function fetchList() {
        try {
            const {data} = await axios.get(url, {
                params: {page: page.value, page_size: pageSize, ...params()},
            });
            items.value = data.results;
            total.value = data.count;
        } catch (error) {
            if (error.response?.status === 404 && page.value > 1) {
                page.value -= 1;
            }
        }
    }

    function stepBackIfLastRemoved() {
        if (items.value.length === 1 && page.value > 1) page.value -= 1;
    }

    watch(page, fetchList);
    return {items, total, page, totalPages, fetchList, stepBackIfLastRemoved};
}