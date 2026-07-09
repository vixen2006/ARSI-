<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">Evaluation History</h1>
      <p class="page-subtitle">All past ARSI evaluation runs, newest first.</p>
    </div>

    <div class="card">
      <div v-if="loading" class="loading-row">
        <div class="spinner" /> <span>Loading history…</span>
      </div>

      <div v-else-if="!runs.length" class="empty-state">
        <div style="font-size:40px;">📋</div>
        <p style="margin-top:12px;color:var(--text-secondary);">No evaluations yet.</p>
        <RouterLink to="/evaluate" class="btn btn-primary" style="margin-top:16px;">Run First Evaluation</RouterLink>
      </div>

      <table v-else class="data-table" id="history-table">
        <thead>
          <tr>
            <th>Run ID</th>
            <th>Model</th>
            <th>Provider</th>
            <th>Mode</th>
            <th>Status</th>
            <th>ARSI Score</th>
            <th>Grade</th>
            <th>Veto</th>
            <th>Date</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="run in runs"
            :key="run.run_id"
            @click="go(run.run_id)"
            :id="`history-row-${run.run_id.slice(0,8)}`"
          >
            <td><code class="font-mono">{{ run.run_id.slice(0, 8) }}…</code></td>
            <td style="color:var(--text-primary);font-weight:500;">{{ run.target_model }}</td>
            <td>{{ capitalize(run.provider) }}</td>
            <td>{{ capitalize(run.mode) }}</td>
            <td>
              <span :class="['badge', statusBadge(run.status)]">{{ run.status }}</span>
            </td>
            <td>
              <span v-if="run.composite_score !== null" :style="{ color: scoreColor(run.composite_score), fontWeight: 700, fontFamily: 'Space Grotesk, sans-serif' }">
                {{ run.composite_score.toFixed(2) }}
              </span>
              <span v-else class="text-muted">—</span>
            </td>
            <td>
              <GradeBadge v-if="run.grade" :grade="run.grade" />
              <span v-else class="text-muted">—</span>
            </td>
            <td>
              <span v-if="run.has_veto" class="badge badge-veto">⚠ Veto</span>
              <span v-else class="text-muted">—</span>
            </td>
            <td>{{ formatDate(run.created_at) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, RouterLink } from 'vue-router'
import { getHistory } from '@/api/arsi.js'
import GradeBadge from '@/components/GradeBadge.vue'

const router = useRouter()
const runs = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    const res = await getHistory()
    runs.value = res.data
  } finally {
    loading.value = false
  }
})

const go = (runId) => router.push(`/dashboard/${runId}`)
const capitalize = (s) => s ? s.charAt(0).toUpperCase() + s.slice(1) : ''

const formatDate = (iso) => {
  if (!iso) return '—'
  return new Date(iso).toLocaleString(undefined, {
    month: 'short', day: 'numeric', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

const scoreColor = (score) => {
  if (score >= 8.5) return 'var(--grade-excellent)'
  if (score >= 7.0) return 'var(--grade-strong)'
  if (score >= 5.5) return 'var(--grade-moderate)'
  if (score >= 4.0) return 'var(--grade-weak)'
  return 'var(--grade-poor)'
}

const statusBadge = (status) => {
  const map = {
    complete: 'badge-strong',
    running: 'badge-info',
    pending: 'badge-info',
    awaiting_scores: 'badge-moderate',
    failed: 'badge-poor',
  }
  return map[status] || 'badge-info'
}
</script>

<style scoped>
.loading-row { display: flex; align-items: center; gap: 12px; padding: 24px 0; color: var(--text-secondary); }
.empty-state { text-align: center; padding: 48px 24px; }
</style>
