import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue'),
    meta: { requiresGuest: true },
  },
  {
    path: '/',
    component: () => import('../components/DefaultLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: '/dashboard',
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/DashboardView.vue'),
      },
      {
        path: 'materials',
        name: 'MaterialList',
        component: () => import('../views/materials/MaterialList.vue'),
      },
      {
        path: 'materials/upload',
        name: 'MaterialUpload',
        component: () => import('../views/materials/MaterialUpload.vue'),
        meta: { roles: ['admin', 'teacher'] },
      },
      {
        path: 'materials/:id',
        name: 'MaterialDetail',
        component: () => import('../views/materials/MaterialDetail.vue'),
      },
      {
        path: 'materials/:id/edit',
        name: 'MaterialEdit',
        component: () => import('../views/materials/MaterialEdit.vue'),
        meta: { roles: ['admin', 'teacher'] },
      },
      {
        path: 'materials/tags',
        name: 'TagManager',
        component: () => import('../views/materials/TagManager.vue'),
        meta: { roles: ['admin', 'teacher'] },
      },
      {
        path: 'assignments',
        name: 'AssignmentList',
        component: () => import('../views/assignments/AssignmentList.vue'),
      },
      {
        path: 'assignments/create',
        name: 'AssignmentCreate',
        component: () => import('../views/assignments/AssignmentCreate.vue'),
        meta: { roles: ['admin', 'teacher'] },
      },
      {
        path: 'assignments/:id',
        name: 'AssignmentDetail',
        component: () => import('../views/assignments/AssignmentDetail.vue'),
      },
      {
        path: 'prompts',
        name: 'PromptList',
        component: () => import('../views/prompts/PromptList.vue'),
      },
      {
        path: 'prompts/create',
        name: 'PromptCreate',
        component: () => import('../views/prompts/PromptCreate.vue'),
      },
      {
        path: 'prompts/:id',
        name: 'PromptDetail',
        component: () => import('../views/prompts/PromptDetail.vue'),
      },
      {
        path: 'prompts/:id/edit',
        name: 'PromptEdit',
        component: () => import('../views/prompts/PromptCreate.vue'),
      },
      {
        path: 'users',
        name: 'UserManager',
        component: () => import('../views/UserManager.vue'),
        meta: { roles: ['admin'] },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, _from, next) => {
  const authStore = useAuthStore()
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
  } else if (to.meta.requiresGuest && authStore.isAuthenticated) {
    next('/dashboard')
  } else if (to.meta.roles && !to.meta.roles.includes(authStore.user?.role)) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
