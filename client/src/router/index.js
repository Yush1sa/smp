import { createRouter, createWebHistory } from 'vue-router'
import ProjectPage from "@/pages/MyProjectPage.vue";
import MainPage from "@/pages/MainPage.vue";
import LoginPage from "@/pages/LoginPage.vue";
import ProjectInfoPage from "@/pages/ProjectInfoPage.vue";
import StageInfoPage from "@/pages/StageInfoPage.vue";
import useProfileStore from "@/stores/profileStore";
import GenerateTS from "@/pages/GenerateTS.vue";


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  linkExactActiveClass: 'active-exact',
  routes: [
    { path: '/', component: MainPage },
    { path: '/login', name: 'login', component: LoginPage },
    { path: '/projects', name: 'projects', component: ProjectPage, meta: { requiresAuth: true } },
    { path: '/projects/:id', name: 'project', component: ProjectInfoPage, meta: { requiresAuth: true } },
    { path: '/stages/:id', name: 'stage', component: StageInfoPage, meta: { requiresAuth: true } },
    { path: '/projects/:id/generate-ts', name: 'generateTS', component: GenerateTS, meta: { requiresAuth: true } }
  ],
})

router.beforeEach(async (to) => {
  const profileStore = useProfileStore();

  if (!profileStore.isInitialized) {
    await profileStore.fetchMe();
  }

  if (to.meta.requiresAuth && !profileStore.isAuthenticated) {
    return { name: 'login' };
  }

  if (to.name === 'login' && profileStore.isAuthenticated) {
    return { name: 'projects' };
  }
});


export default router
