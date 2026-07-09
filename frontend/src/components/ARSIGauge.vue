<template>
  <div class="gauge-wrap">
    <apexchart
      type="radialBar"
      :options="chartOptions"
      :series="[displayPercent]"
      height="260"
    />
    <div class="gauge-center">
      <div class="gauge-score">{{ score !== null ? score.toFixed(1) : '—' }}</div>
      <div class="gauge-label">/ 10.0</div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  score: { type: Number, default: null },
  grade: { type: String, default: null },
})

const gradeColor = computed(() => {
  const map = {
    Excellent: '#00ff88',
    Strong:    '#39ffb1',
    Moderate:  '#f59e0b',
    Weak:      '#fb923c',
    Poor:      '#ff3366',
  }
  return map[props.grade] || '#00ff88'
})

const displayPercent = computed(() =>
  props.score !== null ? Math.round((props.score / 10) * 100) : 0
)

const chartOptions = computed(() => ({
  chart: { type: 'radialBar', background: 'transparent', animations: { enabled: true, speed: 1000 } },
  plotOptions: {
    radialBar: {
      startAngle: -135,
      endAngle: 135,
      hollow: { size: '62%', background: 'transparent' },
      track: {
        background: 'rgba(255,255,255,0.05)',
        strokeWidth: '100%',
      },
      dataLabels: { show: false },
    },
  },
  fill: {
    type: 'gradient',
    gradient: {
      shade: 'dark',
      type: 'horizontal',
      gradientToColors: [gradeColor.value],
      stops: [0, 100],
    },
  },
  colors: ['#00ff88'],
  stroke: { lineCap: 'round' },
  theme: { mode: 'dark' },
}))
</script>

<style scoped>
.gauge-wrap {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}
.gauge-center {
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -44%);
  text-align: center;
  pointer-events: none;
}
.gauge-score {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 42px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.03em;
  line-height: 1;
}
.gauge-label { font-size: 13px; color: var(--text-muted); margin-top: 2px; }
</style>
