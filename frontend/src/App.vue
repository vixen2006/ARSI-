<template>
  <div class="app-shell">
    <!-- Top Floating Glass Navbar -->
    <header class="navbar-glass">
      <div class="navbar-container">
        <RouterLink class="brand-logo-nav" to="/">
          <div class="brand-icon-nav">A</div>
          <div class="brand-text-nav">
            <span class="brand-name-nav">ARSI</span>
            <span class="brand-tagline-nav">AI RELIABILITY INDEX</span>
          </div>
        </RouterLink>

        <nav class="navbar-links">
          <RouterLink to="/" class="nav-item" id="nav-home">Home</RouterLink>
          <RouterLink to="/evaluate" class="nav-item" id="nav-evaluate">Evaluate</RouterLink>
          <RouterLink to="/history" class="nav-item" id="nav-history">History</RouterLink>
          <RouterLink to="/configure" class="nav-item" id="nav-configure">Configure</RouterLink>
        </nav>

        <div class="navbar-status">
          <div :class="['status-dot', backendOk ? 'ok' : 'err']"></div>
          <span class="status-text">
            API {{ backendOk ? 'Connected' : 'Unreachable' }}
          </span>
        </div>
      </div>
    </header>

    <!-- Main -->
    <main class="main-content">
      <RouterView v-slot="{ Component }">
        <Transition name="fade" mode="out-in">
          <component :is="Component" />
        </Transition>
      </RouterView>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink, RouterView } from 'vue-router'
import { healthCheck } from '@/api/arsi.js'

const backendOk = ref(false)

onMounted(async () => {
  try {
    await healthCheck()
    backendOk.value = true
  } catch {
    backendOk.value = false
  }
})
</script>

<style scoped>
.status-dot {
  width: 7px; height: 7px;
  border-radius: 50%;
  flex-shrink: 0;
}
.status-dot.ok  { background: var(--emerald); box-shadow: 0 0 6px var(--emerald); animation: pulse 2s infinite; }
.status-dot.err { background: var(--rose); }

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50%       { opacity: 0.4; }
}
</style>
