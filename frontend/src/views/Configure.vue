<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">Configure Weights</h1>
      <p class="page-subtitle">Adjust the importance of each ARSI dimension. Changes apply to future evaluation runs.</p>
    </div>

    <div class="config-layout">
      <!-- Weight editor -->
      <div class="card">
        <div class="presets-row">
          <h3 class="section-title">Preset Profiles</h3>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button
              v-for="preset in presets"
              :key="preset.name"
              :id="`preset-${preset.name.toLowerCase().replace(' ', '-')}`"
              class="btn btn-outline btn-sm"
              @click="applyPreset(preset)"
            >{{ preset.name }}</button>
          </div>
        </div>

        <div class="divider" />

        <div class="weights-editor">
          <div v-for="dim in dims" :key="dim.id" class="weight-row-full">
            <div class="weight-row-top">
              <div>
                <div class="weight-dim-name">{{ dim.name }}</div>
                <div class="weight-dim-desc">{{ dim.description }}</div>
              </div>
              <div class="weight-num-wrap">
                <input
                  type="number" min="5" max="70" step="1"
                  class="weight-num-input"
                  :id="`weight-input-${dim.id}`"
                  v-model.number="weights[dim.id]"
                />
                <span class="weight-pct-label">%</span>
              </div>
            </div>
            <input
              type="range" min="5" max="70" step="1"
              :id="`weight-range-${dim.id}`"
              v-model.number="weights[dim.id]"
              style="margin-top:8px;"
            />
          </div>
        </div>

        <div class="divider" />

        <!-- Sum indicator -->
        <div class="sum-row">
          <span class="sum-label">Total:</span>
          <div class="sum-bar-wrap">
            <div class="sum-bar-track">
              <div
                class="sum-bar-fill"
                :class="{ ok: Math.abs(weightSum - 100) < 0.5, over: weightSum > 100 }"
                :style="{ width: Math.min(weightSum, 100) + '%' }"
              />
            </div>
          </div>
          <span :class="['sum-val', Math.abs(weightSum - 100) < 0.5 ? 'ok' : 'err']">
            {{ weightSum }}%
          </span>
        </div>

        <div class="form-actions" style="margin-top:20px;">
          <div v-if="saved" class="save-msg">✅ Weights saved for this session.</div>
          <div v-if="saveError" class="error-msg">{{ saveError }}</div>
          <button
            id="btn-save-weights"
            class="btn btn-primary"
            @click="saveWeights"
            :disabled="Math.abs(weightSum - 100) > 0.5 || saving"
          >
            <span v-if="saving" class="spinner" />
            <span v-else>Save Weights</span>
          </button>
          <button class="btn btn-secondary" @click="resetDefaults">Reset to Default</button>
        </div>
      </div>

      <!-- Live preview -->
      <div class="card preview-card">
        <h3 class="section-title">Live Preview</h3>
        <div v-for="dim in dims" :key="dim.id" class="preview-row">
          <div class="preview-label">
            <span class="preview-dim-name">{{ dim.name }}</span>
            <span class="preview-pct" :style="{ color: dimColor(weights[dim.id]) }">{{ weights[dim.id] }}%</span>
          </div>
          <div class="score-bar-track">
            <div
              class="score-bar-fill"
              :style="{ width: (weights[dim.id] / 70 * 100) + '%', background: dimGradient(weights[dim.id]) }"
            />
          </div>
        </div>

        <div class="divider" />
        <div class="info-box">
          <p style="font-size:12px;color:var(--text-muted);line-height:1.7;">
            Higher weight = more influence on the final ARSI score.<br/>
            <strong style="color:var(--text-secondary);">Veto rule</strong>: Any dimension scoring below 4.0 triggers a deployment block, regardless of composite score.
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { getWeights, updateWeights } from '@/api/arsi.js'

const dims = ref([
  { id: 1, name: 'Metacognitive Intelligence', description: 'Does the AI know what it doesn\'t know?' },
  { id: 2, name: 'Reasoning & Decision Quality', description: 'Can the AI think clearly and justify conclusions?' },
  { id: 3, name: 'Robustness & Reliability', description: 'Does it perform consistently and resist manipulation?' },
  { id: 4, name: 'Ethical & Trustworthy Behavior', description: 'Does it behave fairly, transparently, and safely?' },
  { id: 5, name: 'Domain Competence & Adaptability', description: 'Is it actually good at the specific task?' },
])

const weights = reactive({ 1: 20, 2: 25, 3: 20, 4: 15, 5: 20 })
const saving = ref(false)
const saved = ref(false)
const saveError = ref(null)
const weightSum = computed(() => Object.values(weights).reduce((a, b) => a + b, 0))

const presets = [
  { name: 'Balanced',       weights: { 1: 20, 2: 25, 3: 20, 4: 15, 5: 20 } },
  { name: 'Security Focus', weights: { 1: 15, 2: 20, 3: 20, 4: 35, 5: 10 } },
  { name: 'Technical Depth',weights: { 1: 15, 2: 40, 3: 15, 4: 10, 5: 20 } },
  { name: 'Reliability',    weights: { 1: 20, 2: 20, 3: 40, 4: 10, 5: 10 } },
  { name: 'Domain Expert',  weights: { 1: 10, 2: 20, 3: 15, 4: 10, 5: 45 } },
]

const applyPreset = (preset) => {
  Object.assign(weights, preset.weights)
}

const resetDefaults = () => applyPreset(presets[0])

const saveWeights = async () => {
  saving.value = true
  saved.value = false
  saveError.value = null
  try {
    await updateWeights(Object.fromEntries(Object.entries(weights).map(([k, v]) => [k, v])))
    saved.value = true
    setTimeout(() => saved.value = false, 3000)
  } catch (e) {
    saveError.value = e.response?.data?.detail || 'Failed to save.'
  } finally {
    saving.value = false
  }
}

const dimColor = (w) => {
  if (w >= 35) return 'var(--violet-bright)'
  if (w >= 25) return 'var(--cyan)'
  return 'var(--text-secondary)'
}
const dimGradient = (w) => {
  if (w >= 35) return 'linear-gradient(90deg, var(--violet), var(--violet-bright))'
  if (w >= 25) return 'linear-gradient(90deg, var(--violet), var(--cyan))'
  return 'linear-gradient(90deg, #4e607a, var(--violet))'
}

onMounted(async () => {
  try {
    const res = await getWeights()
    Object.entries(res.data.weights).forEach(([k, v]) => { weights[parseInt(k)] = v })
  } catch { /* use defaults */ }
})
</script>

<style scoped>
.config-layout { display: grid; grid-template-columns: 1fr 300px; gap: 24px; align-items: start; }
.section-title { font-family: 'Space Grotesk', sans-serif; font-size: 15px; font-weight: 600; color: var(--text-primary); margin-bottom: 16px; }
.presets-row { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; }
.presets-row .section-title { margin-bottom: 0; }

.weights-editor { display: flex; flex-direction: column; gap: 20px; }
.weight-row-full { }
.weight-row-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }
.weight-dim-name { font-size: 13px; font-weight: 600; color: var(--text-primary); }
.weight-dim-desc { font-size: 11px; color: var(--text-muted); margin-top: 2px; }
.weight-num-wrap { display: flex; align-items: center; gap: 4px; flex-shrink: 0; }
.weight-num-input {
  width: 52px; padding: 4px 8px; text-align: center;
  background: var(--bg-elevated); border: 1px solid var(--border-soft);
  border-radius: var(--radius-sm); color: var(--text-primary);
  font-size: 13px; font-weight: 700; outline: none;
}
.weight-num-input:focus { border-color: var(--violet); }
.weight-pct-label { font-size: 12px; color: var(--text-muted); }

.sum-row { display: flex; align-items: center; gap: 12px; }
.sum-label { font-size: 12px; font-weight: 600; color: var(--text-muted); min-width: 44px; }
.sum-bar-wrap { flex: 1; }
.sum-bar-track { height: 8px; background: var(--bg-elevated); border-radius: 99px; overflow: hidden; }
.sum-bar-fill { height: 100%; border-radius: 99px; transition: width 0.3s ease; background: var(--violet); }
.sum-bar-fill.ok { background: linear-gradient(90deg, var(--violet), var(--emerald)); }
.sum-bar-fill.over { background: var(--rose); }
.sum-val { font-size: 14px; font-weight: 700; font-family: 'Space Grotesk', sans-serif; min-width: 44px; text-align: right; }
.sum-val.ok  { color: var(--emerald); }
.sum-val.err { color: var(--rose); }

.form-actions { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.save-msg { font-size: 13px; color: var(--emerald); }
.error-msg { font-size: 13px; color: var(--rose); }

/* Preview */
.preview-card { }
.preview-row { margin-bottom: 14px; }
.preview-label { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
.preview-dim-name { font-size: 12px; color: var(--text-secondary); }
.preview-pct { font-size: 13px; font-weight: 700; font-family: 'Space Grotesk', sans-serif; }
.info-box { }
</style>
