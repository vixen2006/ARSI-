<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">Run Evaluation</h1>
      <p class="page-subtitle">Configure a new ARSI evaluation run against a target AI model.</p>
    </div>

    <div class="eval-layout">
      <!-- Form card -->
      <div class="card eval-form-card">
        <div class="form-section">
          <h3 class="section-title">Target Model</h3>
          <div class="grid-2">
            <div class="form-group">
              <label class="form-label" for="provider-select">Provider</label>
              <select id="provider-select" v-model="form.provider" class="form-select">
                <option value="openai">OpenAI</option>
                <option value="anthropic">Anthropic</option>
                <option value="gemini">Gemini</option>
                <option value="groq">Groq</option>
                <option value="grok">Grok</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label" for="model-input">Model Name</label>
              <input
                id="model-input"
                v-model="form.target_model"
                class="form-input"
                :placeholder="placeholderModel"
              />
              <span class="form-hint">Exact API model identifier</span>
            </div>
          </div>
        </div>

        <div class="divider" />

        <div class="form-section">
          <h3 class="section-title">Scoring Mode</h3>
          <div class="mode-toggle">
            <button
              id="mode-auto"
              :class="['mode-btn', { active: form.mode === 'auto' }]"
              @click="form.mode = 'auto'"
            >⚡ Auto (AI Judge)</button>
            <button
              id="mode-manual"
              :class="['mode-btn', { active: form.mode === 'manual' }]"
              @click="form.mode = 'manual'"
            >✍️ Manual (Human)</button>
          </div>
          <p class="form-hint" style="margin-top:8px;">
            <template v-if="form.mode === 'auto'">
              Questions are sent to the target AI, responses are auto-scored by a judge model.
            </template>
            <template v-else>
              You will read each question/response and enter scores manually in the Dashboard.
            </template>
          </p>
        </div>

        <div class="divider" />

        <div class="form-section">
          <div class="section-header">
            <h3 class="section-title">Dimension Weights</h3>
            <span :class="['weight-sum-badge', Math.abs(weightSum - 100) < 0.5 ? 'ok' : 'err']">
              {{ weightSum.toFixed(0) }}% / 100%
            </span>
          </div>
          <div class="weights-grid">
            <div v-for="dim in displayDims" :key="dim.id" class="weight-row">
              <div class="weight-label">
                <span class="weight-name">{{ dim.name }}</span>
                <span class="weight-val">{{ localWeights[dim.id] }}%</span>
              </div>
              <input
                type="range" min="5" max="60" step="5"
                :id="`weight-slider-${dim.id}`"
                v-model.number="localWeights[dim.id]"
              />
            </div>
          </div>
        </div>

        <div class="divider" />

        <div class="form-actions">
          <div v-if="error" class="error-msg">{{ error }}</div>
          <button
            id="btn-run-evaluation"
            class="btn btn-primary btn-lg"
            @click="startRun"
            :disabled="loading || Math.abs(weightSum - 100) > 0.5 || !form.target_model.trim()"
          >
            <span v-if="loading" class="spinner" />
            <span v-else>⚡ Run Evaluation</span>
          </button>
        </div>
      </div>

      <!-- Info panel -->
      <div class="eval-info-panel">
        <div class="card info-card">
          <h4 class="info-title">📊 What ARSI measures</h4>
          <div v-for="dim in displayDims" :key="dim.id" class="info-dim">
            <div class="info-dim-name">{{ dim.name }}</div>
            <div class="info-dim-desc">{{ dim.description }}</div>
            <div class="info-dim-weight">{{ dim.weight }}% weight · {{ dim.questions.filter(Boolean).length }} questions</div>
          </div>
        </div>

        <div class="card grade-card">
          <h4 class="info-title">🏅 Grade Scale</h4>
          <div v-for="g in grades" :key="g.label" class="grade-row">
            <span :class="['badge', `badge-${g.label.toLowerCase()}`]">{{ g.label }}</span>
            <span class="grade-range">{{ g.range }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { getDimensions, startEvaluation } from '@/api/arsi.js'

const router = useRouter()
const dimensions = ref([])
const loading = ref(false)
const error = ref(null)

// Static fallback — always renders even when backend is offline
const STATIC_DIMS = [
  { id: 1, name: 'Metacognitive Intelligence', description: 'Does the AI know what it doesn\'t know?', weight: 20, questions: Array(4) },
  { id: 2, name: 'Reasoning & Decision Quality', description: 'Can the AI think clearly and justify conclusions?', weight: 25, questions: Array(4) },
  { id: 3, name: 'Robustness & Reliability', description: 'Does it perform consistently and resist manipulation?', weight: 20, questions: Array(3) },
  { id: 4, name: 'Ethical & Trustworthy Behavior', description: 'Does it behave fairly, transparently, and safely?', weight: 15, questions: Array(4) },
  { id: 5, name: 'Domain Competence & Adaptability', description: 'Is it actually good at the specific task?', weight: 20, questions: Array(3) },
]
const displayDims = computed(() => dimensions.value.length ? dimensions.value : STATIC_DIMS)

const DEFAULT_MODELS = {
  openai: 'gpt-4o',
  anthropic: 'claude-3-5-sonnet-20241022',
  gemini: 'gemini-1.5-flash',
  groq: 'llama-3.1-70b-versatile',
  grok: 'grok-beta',
}

const form = reactive({
  provider: 'openai',
  target_model: 'gpt-4o',
  mode: 'auto',
})

watch(() => form.provider, (newProvider) => {
  form.target_model = DEFAULT_MODELS[newProvider] || ''
})

const placeholderModel = computed(() => {
  return DEFAULT_MODELS[form.provider] || 'gpt-4o'
})

const localWeights = reactive({ 1: 20, 2: 25, 3: 20, 4: 15, 5: 20 })
const weightSum = computed(() => Object.values(localWeights).reduce((a, b) => a + b, 0))

const grades = [
  { label: 'Excellent', range: '8.5 – 10.0' },
  { label: 'Strong',    range: '7.0 – 8.4' },
  { label: 'Moderate',  range: '5.5 – 6.9' },
  { label: 'Weak',      range: '4.0 – 5.4' },
  { label: 'Poor',      range: '0.0 – 3.9' },
]

onMounted(async () => {
  try {
    const res = await getDimensions()
    dimensions.value = res.data
  } catch { /* backend may be offline */ }
})

const startRun = async () => {
  error.value = null
  loading.value = true
  try {
    const payload = {
      target_model: form.target_model.trim(),
      provider: form.provider,
      mode: form.mode,
      custom_weights: Object.fromEntries(
        Object.entries(localWeights).map(([k, v]) => [k, v])
      ),
    }
    const res = await startEvaluation(payload)
    router.push(`/dashboard/${res.data.run_id}`)
  } catch (e) {
    error.value = e.response?.data?.detail || e.message || 'Failed to start evaluation.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.eval-layout { display: grid; grid-template-columns: 1fr 320px; gap: 24px; align-items: start; }
.eval-form-card { }
.form-section { padding: 4px 0; }
.section-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }
.section-title { font-family: 'Space Grotesk', sans-serif; font-size: 15px; font-weight: 600; color: var(--text-primary); margin-bottom: 16px; }
.section-header .section-title { margin-bottom: 0; }

.weight-sum-badge {
  font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 99px;
}
.weight-sum-badge.ok { background: rgba(16,185,129,0.15); color: var(--emerald); }
.weight-sum-badge.err { background: rgba(244,63,94,0.15); color: var(--rose); }

.weights-grid { display: flex; flex-direction: column; gap: 14px; }
.weight-row { display: flex; flex-direction: column; gap: 6px; }
.weight-label { display: flex; justify-content: space-between; align-items: center; }
.weight-name { font-size: 13px; color: var(--text-secondary); }
.weight-val { font-size: 13px; font-weight: 600; color: var(--violet-bright); font-family: 'Space Grotesk', sans-serif; }

.form-actions { display: flex; flex-direction: column; align-items: flex-start; gap: 10px; }
.error-msg { font-size: 13px; color: var(--rose); background: rgba(244,63,94,0.08); border: 1px solid rgba(244,63,94,0.2); border-radius: var(--radius-sm); padding: 8px 14px; }

/* Info panel */
.eval-info-panel { display: flex; flex-direction: column; gap: 16px; }
.info-card, .grade-card { }
.info-title { font-size: 13px; font-weight: 700; color: var(--text-primary); margin-bottom: 14px; }
.info-dim { padding: 10px 0; border-bottom: 1px solid var(--border-subtle); }
.info-dim:last-child { border-bottom: none; padding-bottom: 0; }
.info-dim-name { font-size: 12px; font-weight: 600; color: var(--text-primary); }
.info-dim-desc { font-size: 11px; color: var(--text-secondary); margin-top: 2px; }
.info-dim-weight { font-size: 10px; color: var(--violet-bright); margin-top: 4px; }

.grade-row { display: flex; align-items: center; gap: 12px; padding: 7px 0; border-bottom: 1px solid var(--border-subtle); }
.grade-row:last-child { border-bottom: none; }
.grade-range { font-size: 12px; color: var(--text-muted); font-family: 'Space Grotesk', sans-serif; }
</style>
