import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import VueApexCharts from 'vue3-apexcharts'

import App from './App.vue'
import './style.css'

// ── Routes ────────────────────────────────────────────────────────────────────
const routes = [
  {
    path: '/',
    component: () => import('./views/Home.vue'),
    meta: { title: 'ARSI' },
  },
  {
    path: '/evaluate',
    component: () => import('./views/Evaluate.vue'),
    meta: { title: 'Run Evaluation' },
  },
  {
    path: '/dashboard/:runId',
    component: () => import('./views/Dashboard.vue'),
    meta: { title: 'Dashboard' },
  },
  {
    path: '/history',
    component: () => import('./views/History.vue'),
    meta: { title: 'History' },
  },
  {
    path: '/configure',
    component: () => import('./views/Configure.vue'),
    meta: { title: 'Configure Weights' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.afterEach((to) => {
  document.title = `${to.meta.title || 'ARSI'} — AI Reliability Index`
})

// ── App ───────────────────────────────────────────────────────────────────────
const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(VueApexCharts)
app.mount('#app')
