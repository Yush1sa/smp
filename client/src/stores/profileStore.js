import {defineStore} from "pinia";
import axios from "axios";
import {onBeforeMount, ref} from 'vue'
import Cookies from 'js-cookie';

const useProfileStore = defineStore('profileStore', () => {

    const isAuthenticated = ref(false);
    const userName = ref(null);
    const isInitialized = ref(false);
    const isTotpActive = ref(false);

    async function fetchMe() {
      try {
            const r = await axios.get("/api/profile/me/");
            axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
            isAuthenticated.value = Boolean(r.data.is_authenticated);
            userName.value = isAuthenticated.value ? r.data.username : null;
            isTotpActive.value = r.data.totp_active;
        } catch (e) {
            isAuthenticated.value = false;
            userName.value = null;
        } finally {
            isInitialized.value = true;
        }
    }

    async function login(username, password) {
        const r = await axios.post('/api/profile/login/', {
            username: username,
            password: password,
        })
        await fetchMe()
    }

    async function logout() {
        const r = await axios.post("/api/profile/logout/")
        isTotpActive.value = false;
        await fetchMe()
    }

    return {
        isAuthenticated,
        userName,
        isInitialized,
        isTotpActive,

        fetchMe,
        login,
        logout
    }
})

export default useProfileStore;