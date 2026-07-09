<template>
  <div :class="['dim-card', { veto: dim.is_veto_flagged, expanded: isOpen }]" :id="`dim-card-${dim.dimension_id}`">
    <!-- Card Header -->
    <div class="dim-header" @click="isOpen = !isOpen">
      <div class="dim-title-row">
        <div class="dim-id-badge">D{{ dim.dimension_id }}</div>
        <div class="dim-info">
          <div class="dim-name">{{ dim.dimension_name }}</div>
          <div class="dim-weight">Weight: {{ dim.weight }}%</div>
        </div>
        <div class="dim-right">
          <span v-if="dim.is_veto_flagged" class="badge badge-veto">⚠ Veto</span>
          <span class="dim-score-num" :style="{ color: scoreColor }">
            {{ dim.score !== null ? dim.score.toFixed(1) : '—' }}
          </span>
          <span class="dim-chevron" :class="{ rotated: isOpen }">▾</span>
        </div>
      </div>

      <!-- Score bar -->
      <div class="dim-bar-wrap">
        <div class="score-bar-track">
          <div
            class="score-bar-fill"
            :class="{ veto: dim.is_veto_flagged }"
            :style="{ width: barWidth }"
          />
        </div>
      </div>
    </div>

    <!-- Expandable Q&A panel -->
    <Transition name="collapse">
      <div v-if="isOpen" class="dim-body">
        <QuestionPanel
          :dimension-id="dim.dimension_id"
          :questions="questions"
          :scores="scores"
          :mode="mode"
          :run-id="runId"
          :is-complete="isComplete"
          @scored="emit('scored')"
        />
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import QuestionPanel from './QuestionPanel.vue'

const props = defineProps({
  dim:        { type: Object, required: true },
  questions:  { type: Array,  default: () => [] },
  scores:     { type: Array,  default: () => [] },
  mode:       { type: String, default: 'auto' },
  runId:      { type: String, default: null },
  isComplete: { type: Boolean, default: false },
})
const emit = defineEmits(['scored'])

const isOpen = ref(false)

const scoreColor = computed(() => {
  const s = props.dim.score
  if (s === null) return 'var(--text-muted)'
  if (s >= 8.5) return 'var(--grade-excellent)'
  if (s >= 7.0) return 'var(--grade-strong)'
  if (s >= 5.5) return 'var(--grade-moderate)'
  if (s >= 4.0) return 'var(--grade-weak)'
  return 'var(--grade-poor)'
})

const barWidth = computed(() => {
  const s = props.dim.score
  return s !== null ? `${(s / 10) * 100}%` : '0%'
})
</script>

<style scoped>
.dim-card {
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  overflow: hidden;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.dim-card.veto {
  border-color: rgba(244,63,94,0.3);
  box-shadow: 0 0 20px rgba(244,63,94,0.08);
}
.dim-card.expanded { border-color: var(--border-accent); }
.dim-card:hover { border-color: var(--border-soft); }

.dim-header { padding: 18px 20px; cursor: pointer; }
.dim-title-row {
  display: flex; align-items: center; gap: 12px;
  margin-bottom: 14px;
}
.dim-id-badge {
  font-size: 10px; font-weight: 800; letter-spacing: 0.06em;
  background: var(--violet-dim); color: var(--violet-bright);
  border: 1px solid var(--border-accent);
  border-radius: var(--radius-sm); padding: 3px 8px;
  flex-shrink: 0;
}
.dim-info { flex: 1; min-width: 0; }
.dim-name { font-size: 14px; font-weight: 600; color: var(--text-primary); line-height: 1.3; }
.dim-weight { font-size: 11px; color: var(--text-muted); margin-top: 2px; }

.dim-right { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.dim-score-num {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 22px; font-weight: 700;
}
.dim-chevron { font-size: 14px; color: var(--text-muted); transition: transform 0.25s ease; }
.dim-chevron.rotated { transform: rotate(180deg); }

.dim-bar-wrap { }
.dim-body {
  padding: 0 20px 18px;
  border-top: 1px solid var(--border-subtle);
  padding-top: 16px;
}
</style>
