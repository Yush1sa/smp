import { ref, watch } from "vue";

export function useTableFilters(defaultFactory, { page, fetchList, delay = 300 } = {}) {
  const filters = ref(defaultFactory());

  const cleanParams = () =>
    Object.fromEntries(
      Object.entries(filters.value).filter(([, v]) => v !== "" && v !== null && v !== undefined)
    );

  let timer = null;
  watch(
    filters,
    () => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        if (page && page.value !== 1) page.value = 1;
        else if (fetchList) fetchList();
      }, delay);
    },
    { deep: true }
  );

  const resetFilters = () => {
    filters.value = defaultFactory();
  };

  return { filters, cleanParams, resetFilters };
}
