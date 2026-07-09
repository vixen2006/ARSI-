<template>
  <span :class="['badge', badgeClass]" :id="`grade-badge-${grade}`">
    <span class="badge-dot"></span>
    {{ grade || 'N/A' }}
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  grade: { type: String, default: null },
})

const badgeClass = computed(() => {
  const map = {
    Excellent: 'badge-excellent',
    Strong:    'badge-strong',
    Moderate:  'badge-moderate',
    Weak:      'badge-weak',
    Poor:      'badge-poor',
  }
  return map[props.grade] || 'badge-info'
})
</script>

<style scoped>
.badge-dot {
  width: 5px; height: 5px;
  border-radius: 50%;
  background: currentColor;
  display: inline-block;
}
</style>
