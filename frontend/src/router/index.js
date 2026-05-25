import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'

const routes = [
  {
    path: '/',
    component: () => import('@/views/HomeView.vue'),
    meta: { showNav: true },
  },
  {
    path: '/story/:id',
    component: () => import('@/views/StoryView.vue'),
    meta: { showNav: true },
  },
  {
    path: '/list',
    component: () => import('@/views/ListView.vue'),
    meta: { showNav: true },
  },
  {
    path: '/board',
    component: () => import('@/views/BoardView.vue'),
    meta: { showNav: true },
  },
  {
    path: '/ai-story',
    component: () => import('@/views/AiStoryView.vue'),
    meta: { showNav: true, requiresAuth: true },
  },
  {
    path: '/upload',
    component: () => import('@/views/UploadView.vue'),
    meta: { showNav: true, requiresAuth: true },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach((to, from, next) => {
  if (to.meta.requiresAuth) {
    const authStore = useAuthStore()
    if (!authStore.isAuthenticated) {
      // Store intended path and redirect after login
      sessionStorage.setItem('redirectAfterAuth', to.fullPath)
    }
  }
  next()
})

export default router
