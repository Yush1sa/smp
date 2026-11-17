import {useRoute, useRouter} from "vue-router";
import {computed, ref, watch} from "vue";
import axios from "axios";
import {errorText} from "@/utils/errors.js";
import {TOAST_OPTS} from "@/constants.js";
import {toast} from "vue3-toastify";

export function usePaginatedList({ url, pageSize, params = () => ({}) }) {
    const route = useRoute();
    const router = useRouter();
    const items = ref([]);
    const total = ref(0);
    const loading = ref(false);

    const page = computed({
        get: () => Number(route.query.page) || 1,
        set: (n) => router.push({query: {...route.query, page: n}}),
    });
    const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)));

    async function fetchList() {
        loading.value = true;
        try {
            const {data} = await axios.get(url, {
                params: {page: page.value, page_size: pageSize, ...params()},
            });
            items.value = data.results;
            total.value = data.count;
        } catch (error) {
            if (error.response?.status === 404 && page.value > 1) {
                page.value -= 1;
                return;
            }
            toast.error(errorText(error), TOAST_OPTS);
        } finally {
            loading.value = false;
        }
    }

    function stepBackIfLastRemoved() {
        if (items.value.length === 1 && page.value > 1) page.value -= 1;
    }

    watch(page, fetchList);
    return {items, total, loading, page, totalPages, fetchList, stepBackIfLastRemoved};
}