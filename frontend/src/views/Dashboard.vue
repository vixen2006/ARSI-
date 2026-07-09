<template>
  <div>
    <!-- Loading state -->
    <div v-if="loading" class="loading-state">
      <div class="spinner" style="width:36px;height:36px;border-width:3px" />
      <div style="color:var(--text-secondary);margin-top:16px;">Loading evaluation…</div>
    </div>

    <!-- Error state -->
    <div v-else-if="error" class="error-state">
      <div style="font-size:48px">⚠️</div>
      <h2 class="page-title" style="margin-top:12px;">Error</h2>
      <p class="page-subtitle">{{ error }}</p>
      <RouterLink to="/evaluate" class="btn btn-primary" style="margin-top:20px">Start New Run</RouterLink>
    </div>

    <!-- Running state (auto mode, polling) -->
    <div v-else-if="run && run.status === 'running'" class="running-state">
      <div class="page-header">
        <h1 class="page-title">Evaluation In Progress</h1>
        <p class="page-subtitle">Querying {{ run.target_model }} and auto-scoring responses…</p>
      </div>
      <div class="card running-card">
        <div class="spinner" style="width:48px;height:48px;border-width:3px" />
        <p style="color:var(--text-secondary);margin-top:20px;font-size:14px;">
          This may take 1–2 minutes. The page will update automatically.
        </p>
        <div class="run-meta">
          <span class="run-meta-item">Model: <strong>{{ run.target_model }}</strong></span>
          <span class="run-meta-item">Provider: <strong>{{ run.provider }}</strong></span>
          <span class="run-meta-item">Run ID: <code class="font-mono">{{ run.run_id.slice(0, 8) }}</code></span>
        </div>
      </div>
    </div>

    <!-- Results -->
    <div v-else-if="run">
      <!-- Header -->
      <div class="page-header dash-header">
        <div>
          <h1 class="page-title">ARSI Dashboard</h1>
          <p class="page-subtitle">
            {{ run.target_model }} · {{ run.provider }} · {{ run.mode }} scoring
            <span :class="['badge', 'badge-info']" style="margin-left:8px;font-size:10px;">
              {{ run.status }}
            </span>
          </p>
        </div>
        <RouterLink to="/evaluate" class="btn btn-secondary btn-sm">+ New Run</RouterLink>
      </div>

      <!-- Veto alerts -->
      <div v-if="arsiResult?.has_veto" class="veto-alerts">
        <div class="alert-veto">
          <span class="alert-icon">🚫</span>
          <div class="alert-text">
            <strong>Veto Flag Active</strong>
            One or more dimensions scored below 4.0. Deployment is NOT recommended regardless of composite score.
            Flagged: {{ vetoNames.join(', ') }}
          </div>
        </div>
      </div>

      <!-- Hero row: Gauge + Grade + Radar -->
      <div class="hero-row">
        <div class="card gauge-card">
          <div class="card-label">ARSI Composite</div>
          <ARSIGauge :score="arsiResult?.composite_score" :grade="arsiResult?.grade" />
          <div class="gauge-footer">
            <GradeBadge :grade="arsiResult?.grade" />
            <p class="deploy-rec">{{ arsiResult?.deployment_recommendation }}</p>
          </div>
        </div>

        <div class="card radar-card">
          <div class="card-label">Dimension Radar</div>
          <RadarChart v-if="run.dimension_scores.length" :dimension-scores="run.dimension_scores" />
          <div v-else class="empty-chart">Awaiting scores…</div>
        </div>
      </div>

      <!-- Dimension cards -->
      <div class="dim-section">
        <h2 class="section-heading">Dimension Breakdown</h2>
        <div v-if="run.dimension_scores.length" class="dim-cards-grid">
          <DimensionCard
            v-for="ds in run.dimension_scores"
            :key="ds.dimension_id"
            :dim="ds"
            :questions="getQuestions(ds.dimension_id)"
            :scores="run.question_scores"
            :mode="run.mode"
            :run-id="run.run_id"
            :is-complete="run.status === 'complete'"
            @scored="refreshRun"
          />
        </div>
        <div v-else-if="run.mode === 'manual' && run.status === 'awaiting_scores'" class="manual-hint card">
          <h3 style="color:var(--violet-bright);margin-bottom:8px;">Manual Scoring Mode</h3>
          <p style="color:var(--text-secondary);font-size:13px;">
            Expand each dimension card below to enter scores (0–10) for each question.
            ARSI will be computed automatically as you score.
          </p>
          <div class="dim-cards-grid" style="margin-top:20px;">
            <DimensionCard
              v-for="ds in stubDimensionScores"
              :key="ds.dimension_id"
              :dim="ds"
              :questions="getQuestions(ds.dimension_id)"
              :scores="run.question_scores"
              :mode="run.mode"
              :run-id="run.run_id"
              :is-complete="false"
              @scored="refreshRun"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { getEvaluation, getDimensions } from '@/api/arsi.js'
import ARSIGauge from '@/components/ARSIGauge.vue'
import RadarChart from '@/components/RadarChart.vue'
import DimensionCard from '@/components/DimensionCard.vue'
import GradeBadge from '@/components/GradeBadge.vue'

const route = useRoute()
const run = ref(null)
const dimensions = ref([])
const loading = ref(true)
const error = ref(null)
let pollTimer = null

const arsiResult = computed(() => run.value?.arsi_result)

const vetoNames = computed(() => {
  if (!arsiResult.value?.veto_dimensions || !run.value?.dimension_scores) return []
  return arsiResult.value.veto_dimensions.map(id => {
    const ds = run.value.dimension_scores.find(d => d.dimension_id === id)
    return ds?.dimension_name || `Dimension ${id}`
  })
})

const getQuestions = (dimId) => {
  const d = dimensions.value.find(d => d.id === dimId)
  return d?.questions || []
}

// Stub dimension scores for manual mode (before any scoring happens)
const stubDimensionScores = computed(() => {
  return dimensions.value.map(d => ({
    dimension_id: d.id,
    dimension_name: d.name,
    score: null,
    weight: d.weight,
    is_veto_flagged: false,
  }))
})

const fetchRun = async () => {
  try {
    const [runRes, dimRes] = await Promise.all([
      getEvaluation(route.params.runId),
      getDimensions(),
    ])
    run.value = runRes.data
    dimensions.value = dimRes.data
    loading.value = false

    // Poll if still running
    if (run.value.status === 'running' || run.value.status === 'pending') {
      if (!pollTimer) {
        pollTimer = setInterval(refreshRun, 2500)
      }
    } else {
      clearInterval(pollTimer)
      pollTimer = null
    }
  } catch (e) {
    error.value = e.response?.data?.detail || 'Could not load evaluation.'
    loading.value = false
  }
}

const refreshRun = async () => {
  try {
    const [runRes, dimRes] = await Promise.all([
      getEvaluation(route.params.runId),
      getDimensions(),
    ])
    run.value = runRes.data
    dimensions.value = dimRes.data

    if (run.value.status !== 'running' && run.value.status !== 'pending') {
      clearInterval(pollTimer)
      pollTimer = null
    }
  } catch { /* silent */ }
}

onMounted(fetchRun)
onUnmounted(() => clearInterval(pollTimer))
</script>

<style scoped>
.loading-state, .error-state, .running-state { text-align: center; padding: 80px 40px; }
.running-card { text-align: center; padding: 48px; max-width: 500px; margin: 0 auto; }
.run-meta { display: flex; gap: 20px; justify-content: center; margin-top: 20px; flex-wrap: wrap; }
.run-meta-item { font-size: 12px; color: var(--text-muted); }
.run-meta-item strong { color: var(--text-secondary); }

.dash-header { display: flex; align-items: flex-start; justify-content: space-between; }
.veto-alerts { margin-bottom: 24px; }

.hero-row { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 28px; }
.gauge-card { display: flex; flex-direction: column; align-items: center; }
.card-label { font-size: 11px; font-weight: 700; letter-spacing: 0.08em; color: var(--text-muted); text-transform: uppercase; margin-bottom: 8px; align-self: flex-start; }
.gauge-footer { text-align: center; margin-top: 8px; }
.deploy-rec { font-size: 12px; color: var(--text-muted); margin-top: 8px; max-width: 220px; }
.radar-card { }
.empty-chart { display: grid; place-items: center; height: 200px; color: var(--text-muted); font-size: 13px; }

.dim-section { }
.section-heading { font-family: 'Space Grotesk', sans-serif; font-size: 18px; font-weight: 700; color: var(--text-primary); margin-bottom: 16px; }
.dim-cards-grid { display: flex; flex-direction: column; gap: 12px; }
.manual-hint { padding: 24px; }
</style>
