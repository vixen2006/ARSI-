<template>
  <apexchart
    type="radar"
    :options="chartOptions"
    :series="series"
    height="340"
  />
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  dimensionScores: { type: Array, default: () => [] },
  // [{dimension_id, dimension_name, score, is_veto_flagged}]
})

const series = computed(() => [{
  name: 'Score',
  data: props.dimensionScores.map(d => d.score !== null ? parseFloat(d.score.toFixed(1)) : 0),
}])

const chartOptions = computed(() => ({
  chart: { type: 'radar', background: 'transparent', toolbar: { show: false } },
  xaxis: {
    categories: props.dimensionScores.map(d => {
      // Shorten labels for radar
      const short = {
        'Metacognitive Intelligence': 'Metacognition',
        'Reasoning & Decision Quality': 'Reasoning',
        'Robustness & Reliability': 'Robustness',
        'Ethical & Trustworthy Behavior': 'Ethics',
        'Domain Competence & Adaptability': 'Competence',
      }
      return short[d.dimension_name] || d.dimension_name
    }),
    labels: {
      style: { colors: Array(5).fill('#8b9dc3'), fontSize: '12px', fontFamily: 'Inter, sans-serif' },
    },
  },
  yaxis: { show: false, min: 0, max: 10 },
  fill: {
    type: 'gradient',
    gradient: {
      shade: 'dark',
      type: 'horizontal',
      colorStops: [
        [{ offset: 0, color: '#00ff88', opacity: 0.3 }, { offset: 100, color: '#39ffb1', opacity: 0.3 }],
      ],
    },
  },
  stroke: {
    width: 2,
    colors: ['#00ff88'],
  },
  markers: {
    size: 5,
    colors: ['#00ff88'],
    strokeColors: '#39ffb1',
    strokeWidth: 2,
    hover: { size: 7 },
  },
  plotOptions: {
    radar: {
      polygons: {
        strokeColors: 'rgba(0, 255, 136, 0.1)',
        fill: { colors: ['rgba(4, 4, 4, 0.65)', 'rgba(8, 8, 8, 0.65)'] },
      },
    },
  },
  tooltip: {
    theme: 'dark',
    y: { formatter: (val) => val.toFixed(1) + ' / 10' },
  },
  theme: { mode: 'dark' },
}))
</script>
