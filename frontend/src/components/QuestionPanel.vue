<template>
  <div class="q-panel">
    <div
      v-for="(q, idx) in questions"
      :key="`q-${dimensionId}-${q.id}`"
      class="q-item"
      :id="`question-${dimensionId}-${q.id}`"
    >
      <!-- Question header (always visible) -->
      <button
        class="q-header"
        @click="toggle(idx)"
        :aria-expanded="open[idx]"
      >
        <div class="q-meta">
          <span class="q-num">Q{{ q.id }}</span>
          <span class="q-text">{{ q.text.slice(0, 80) }}{{ q.text.length > 80 ? '…' : '' }}</span>
        </div>
        <div class="q-header-right">
          <span :class="['q-score-chip', scoreChipClass(getScore(q))]">
            {{ getScore(q) !== null ? getScore(q).toFixed(1) : '—' }}
          </span>
          <!-- Manual input -->
          <div v-if="mode === 'manual' && !isComplete" class="q-manual-wrap" @click.stop>
            <input
              type="number" min="0" max="10" step="0.5"
              class="q-manual-input"
              :value="pendingScore[`${dimensionId}-${q.id}`]"
              @input="e => pendingScore[`${dimensionId}-${q.id}`] = e.target.value"
              :id="`score-input-${dimensionId}-${q.id}`"
              placeholder="0–10"
            />
            <button
              class="btn btn-primary btn-sm"
              @click="submitScore(q)"
              :disabled="submitting[`${dimensionId}-${q.id}`]"
            >Save</button>
          </div>
          <span class="q-chevron" :class="{ rotated: open[idx] }">▾</span>
        </div>
      </button>

      <!-- Expanded content -->
      <Transition name="collapse">
        <div v-if="open[idx]" class="q-body">
          <div class="q-section">
            <div class="q-section-label">Full Question</div>
            <div class="q-section-text">{{ q.text }}</div>
          </div>

          <div v-if="getResponse(q)" class="q-section">
            <div class="q-section-label">AI Response</div>
            <div class="q-response">{{ getResponse(q) }}</div>
          </div>
          <div v-else class="q-section">
            <div class="q-section-text text-muted" style="font-style:italic">
              {{ mode === 'manual' ? 'No AI response recorded (manual mode).' : 'Awaiting AI response…' }}
            </div>
          </div>

          <div v-if="getReason(q)" class="q-section">
            <div class="q-section-label">Judge Reasoning</div>
            <div class="q-reason">{{ getReason(q) }}</div>
          </div>

          <div class="q-rubric">
            <div class="q-section-label">Rubric</div>
            <div class="q-rubric-text">{{ q.rubric }}</div>
          </div>
        </div>
      </Transition>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import { submitScore as apiSubmitScore } from '@/api/arsi.js'

const props = defineProps({
  dimensionId: { type: Number, required: true },
  questions:   { type: Array,  default: () => [] },
  scores:      { type: Array,  default: () => [] }, // QuestionScoreOut[]
  mode:        { type: String, default: 'auto' },
  runId:       { type: String, default: null },
  isComplete:  { type: Boolean, default: false },
})
const emit = defineEmits(['scored'])

const open = reactive({})
const pendingScore = reactive({})
const submitting = reactive({})

const toggle = (idx) => { open[idx] = !open[idx] }

const getScoreRecord = (q) =>
  props.scores.find(s => s.dimension_id === props.dimensionId && s.question_id === q.id)

const getScore = (q) => {
  const r = getScoreRecord(q)
  return r?.score ?? null
}
const getResponse = (q) => getScoreRecord(q)?.raw_response || null
const getReason = (q) => getScoreRecord(q)?.reason || null

const scoreChipClass = (score) => {
  if (score === null) return 'chip-pending'
  if (score >= 8.5)  return 'chip-excellent'
  if (score >= 7)    return 'chip-strong'
  if (score >= 5.5)  return 'chip-moderate'
  if (score >= 4)    return 'chip-weak'
  return 'chip-poor'
}

const submitScore = async (q) => {
  const key = `${props.dimensionId}-${q.id}`
  const val = parseFloat(pendingScore[key])
  if (isNaN(val) || val < 0 || val > 10) return alert('Enter a score between 0 and 10')
  submitting[key] = true
  try {
    await apiSubmitScore({
      run_id: props.runId,
      dimension_id: props.dimensionId,
      question_id: q.id,
      score: val,
    })
    emit('scored')
  } catch (e) {
    alert('Failed to save score: ' + (e.response?.data?.detail || e.message))
  } finally {
    submitting[key] = false
  }
}
</script>

<style scoped>
.q-panel { display: flex; flex-direction: column; gap: 8px; }
.q-item { background: var(--bg-elevated); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); overflow: hidden; }
.q-header {
  width: 100%; display: flex; align-items: center; justify-content: space-between;
  padding: 14px 16px; background: none; border: none; cursor: pointer;
  gap: 12px; text-align: left;
}
.q-meta { display: flex; align-items: flex-start; gap: 10px; flex: 1; min-width: 0; }
.q-num {
  flex-shrink: 0; font-size: 10px; font-weight: 700; letter-spacing: 0.08em;
  color: var(--violet-bright); background: var(--violet-dim); border-radius: 4px;
  padding: 2px 7px; margin-top: 2px;
}
.q-text { font-size: 13px; color: var(--text-secondary); line-height: 1.5; }
.q-header-right { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.q-score-chip {
  font-size: 13px; font-weight: 700; font-family: 'Space Grotesk', sans-serif;
  min-width: 36px; text-align: center;
  padding: 3px 10px; border-radius: 99px;
}
.chip-pending  { background: var(--bg-card); color: var(--text-muted); border: 1px solid var(--border-subtle); }
.chip-excellent{ background: rgba(16,185,129,0.15); color: #10b981; }
.chip-strong   { background: rgba(34,211,238,0.12); color: #22d3ee; }
.chip-moderate { background: rgba(245,158,11,0.12); color: #f59e0b; }
.chip-weak     { background: rgba(251,146,60,0.12); color: #fb923c; }
.chip-poor     { background: rgba(244,63,94,0.12);  color: #f43f5e; }

.q-manual-wrap { display: flex; align-items: center; gap: 6px; }
.q-manual-input {
  width: 64px; padding: 5px 8px;
  background: var(--bg-card); border: 1px solid var(--border-soft);
  border-radius: var(--radius-sm); color: var(--text-primary);
  font-size: 13px; outline: none; text-align: center;
}
.q-manual-input:focus { border-color: var(--violet); }

.q-chevron { font-size: 14px; color: var(--text-muted); transition: transform 0.25s ease; }
.q-chevron.rotated { transform: rotate(180deg); }

.q-body { padding: 0 16px 16px; display: flex; flex-direction: column; gap: 14px; }
.q-section { display: flex; flex-direction: column; gap: 6px; }
.q-section-label {
  font-size: 10px; font-weight: 700; letter-spacing: 0.1em;
  color: var(--text-muted); text-transform: uppercase;
}
.q-section-text { font-size: 13px; color: var(--text-secondary); line-height: 1.6; }
.q-response {
  font-size: 12.5px; color: var(--text-secondary);
  background: var(--bg-card); border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm); padding: 12px 14px;
  line-height: 1.7; max-height: 200px; overflow-y: auto;
  white-space: pre-wrap; word-break: break-word;
}
.q-reason {
  font-size: 12px; color: var(--cyan); font-style: italic;
  background: var(--cyan-dim); border: 1px solid rgba(34,211,238,0.15);
  border-radius: var(--radius-sm); padding: 8px 12px; line-height: 1.6;
}
.q-rubric { background: var(--bg-card); border-radius: var(--radius-sm); padding: 10px 12px; }
.q-rubric-text { font-size: 11px; color: var(--text-muted); line-height: 1.6; margin-top: 4px; }
</style>
