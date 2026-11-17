import { toast } from "vue3-toastify";
import { errorText } from "@/utils/errors";

const toastOpts = { autoClose: 2000, position: "top-center" };

export function useActions(refresh) {
  async function handleAction(asyncFn, successMessage) {
    try {
      await asyncFn();
      if (successMessage) toast.success(successMessage, toastOpts);
      await refresh();
    } catch (error) {
      toast.error(errorText(error), toastOpts);
    }
  }
  return { handleAction };
}
