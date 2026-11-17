import { createRouter, createWebHistory } from 'vue-router'
import ProjectPage from "@/pages/MyProjectPage.vue";
import MainPage from "@/pages/MainPage.vue";
import LoginPage from "@/pages/LoginPage.vue";
import ProjectInfoPage from "@/pages/ProjectInfoPage.vue";
import StageInfoPage from "@/pages/StageInfoPage.vue";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  linkExactActiveClass: 'active-exact',
  routes: [
    {
      path: '/',
      component: MainPage
    },
    {
      path: '/login',
      name: 'login',
      component: LoginPage
    },
    {
      path: '/projects',
      name: 'projects',
      component: ProjectPage
    },
    {
      path: '/projects/:id',
      name: 'project',
      component: ProjectInfoPage
    },
    {
      path: '/stages/:id',
      name: 'stage',
      component: StageInfoPage
    }
  ],
})

export default router
