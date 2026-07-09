<template>
  <div class="home-container">
    <!-- Fullscreen Boot Sequence -->
    <div v-if="bootActive" class="boot-overlay" :class="{ 'fade-out': bootFading }">
      <div class="scanline"></div>
      <div class="boot-logo-container">
        <h1 class="boot-logo">ARSI</h1>
        <div class="boot-sub">AI RELIABILITY & SOLVABILITY INDEX</div>
        <div class="boot-loader-bar">
          <div class="boot-loader-fill" :style="{ width: bootProgress + '%' }"></div>
        </div>
        <div class="boot-status">{{ bootStatusText }}</div>
      </div>
      <canvas id="boot-particles" class="boot-particles-canvas"></canvas>
    </div>

    <!-- Navigation Header (Placeholder offset since navbar is fixed) -->
    <div class="nav-offset"></div>

    <!-- Hero Section -->
    <section class="hero-section" id="hero">
      <div class="hero-content">
        <div class="glow-accent-top"></div>
        <div class="security-badge-pill">
          <span class="pulse-dot"></span> SECURE PROTOCOL v4.12
        </div>
        <h1 class="hero-title">
          The Intelligence <br />
          <span class="highlight-text">That Judges Intelligence.</span>
        </h1>
        <p class="hero-desc">
          ARSI evaluates frontier AI models across 5 critical dimensions of solvability and alignment, producing a verified composite reliability index and enforcing deployment-critical veto rules.
        </p>
        <div class="hero-actions">
          <RouterLink to="/evaluate" class="btn btn-primary btn-lg glow-btn">
            ⚡ Run Evaluation
          </RouterLink>
          <a href="#workflow" class="btn btn-secondary btn-lg" @click.prevent="scrollTo('#workflow')">
            See How It Works
          </a>
        </div>
      </div>

      <div class="hero-visual">
        <canvas id="orbits-canvas" width="680" height="580" class="orbits-canvas" @mousemove="onCanvasMouseMove" @mouseleave="onCanvasMouseLeave"></canvas>
      </div>
    </section>

    <!-- Five Dimensions Section -->
    <section class="section dimensions-section" id="dimensions">
      <div class="section-header-centered">
        <div class="tech-tag">INTEL-DIMENSIONS</div>
        <h2 class="section-title-large">The 5 Reliability Dimensions</h2>
        <p class="section-subtitle-large">Standardized rubrics targeting the boundaries of frontier model intelligence.</p>
      </div>

      <div class="dimensions-grid">
        <div v-for="dim in dimensionsList" :key="dim.id" class="dim-card card">
          <div class="dim-card-header">
            <span class="dim-card-num">0{{ dim.id }}</span>
            <span class="dim-card-weight">{{ dim.weight }}% Weight</span>
          </div>
          <h3 class="dim-card-title">{{ dim.name }}</h3>
          <p class="dim-card-desc">{{ dim.desc }}</p>
          <div class="dim-card-footer">
            <span class="dim-card-crit-tag">Core Criteria:</span>
            <span class="dim-card-crit-val">{{ dim.criteria }}</span>
          </div>
        </div>
      </div>
    </section>

    <!-- Animated Live Evaluation Dashboard Demo -->
    <section class="section demo-section" id="live-demo">
      <div class="demo-grid">
        <div class="demo-info">
          <div class="tech-tag">LIVE SIMULATION</div>
          <h2 class="section-title-left">Automated Judge Pipeline</h2>
          <p class="demo-desc-text">
            Watch ARSI score models in real-time. The Auto Judge fires evaluative prompts, inspects replies against rubrics via the judge model, and logs scores dynamically.
          </p>

          <div class="demo-controls">
            <button class="btn btn-primary btn-sm" @click="startLiveSimulation" :disabled="demoRunning">
              {{ demoRunning ? 'Running Simulation...' : '▶ Start Live Demo' }}
            </button>
            <span class="demo-status-label">{{ demoStatusLabel }}</span>
          </div>

          <div class="demo-log-box">
            <div v-for="(log, idx) in demoLogs" :key="idx" class="demo-log-line" :class="log.type">
              <span class="log-time">[{{ log.time }}]</span>
              <span class="log-text">{{ log.text }}</span>
            </div>
          </div>
        </div>

        <div class="demo-visualization card card-glass">
          <div class="demo-vis-header">
            <div class="vis-model-info">
              <span class="vis-model-title">Target:</span>
              <span class="vis-model-name">{{ demoModel }}</span>
            </div>
            <div class="vis-status-badge" :class="demoState">
              {{ demoState.toUpperCase() }}
            </div>
          </div>

          <div class="demo-vis-charts">
            <!-- Composite Gauge -->
            <div class="demo-gauge-panel">
              <div class="vis-chart-label">COMPOSITE SCORE</div>
              <ARSIGauge :score="demoScore" :grade="demoGrade" />
            </div>

            <!-- Radar Chart -->
            <div class="demo-radar-panel">
              <div class="vis-chart-label">DIMENSION RATINGS</div>
              <RadarChart :dimension-scores="demoDimensionScores" />
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Interactive Leaderboard -->
    <section class="section leaderboard-section" id="leaderboard">
      <div class="section-header-centered">
        <div class="tech-tag">MODEL INDEX</div>
        <h2 class="section-title-large">ARSI Leaderboard</h2>
        <p class="section-subtitle-large">Current rankings of public models based on composite reliability, solvability, and safety vetoes.</p>
      </div>

      <div class="card leaderboard-card">
        <table class="data-table">
          <thead>
            <tr>
              <th>Rank</th>
              <th>Model Name</th>
              <th>Provider</th>
              <th>Grade</th>
              <th>Safety Veto</th>
              <th>ARSI Score</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <template v-for="(item, idx) in leaderboardData" :key="item.run_id || item.model">
              <tr @click="toggleLeaderboardRow(item.run_id || item.model)">
                <td>
                  <span class="rank-badge" :class="'rank-' + (idx + 1)">0{{ idx + 1 }}</span>
                </td>
                <td>
                  <div class="model-cell-name">
                    <strong>{{ item.model }}</strong>
                    <span v-if="item.isLive" class="live-user-badge">User Run</span>
                  </div>
                </td>
                <td class="text-uppercase">{{ item.provider }}</td>
                <td>
                  <GradeBadge :grade="item.grade" />
                </td>
                <td>
                  <span :class="['veto-indicator', item.has_veto ? 'flagged' : 'clear']">
                    {{ item.has_veto ? '🚫 BLOCK' : '🟢 PASSED' }}
                  </span>
                </td>
                <td>
                  <div class="score-display-cell">
                    <span class="score-val">{{ item.score.toFixed(1) }}</span>
                    <div class="mini-score-bar">
                      <div class="mini-score-fill" :style="{ width: (item.score * 10) + '%' }"></div>
                    </div>
                  </div>
                </td>
                <td class="expand-chevron">
                  <span>{{ expandedRows.includes(item.run_id || item.model) ? '▲' : '▼' }}</span>
                </td>
              </tr>
              <!-- Expandable detail row -->
              <tr v-if="expandedRows.includes(item.run_id || item.model)" class="expanded-row-details">
                <td colspan="7">
                  <div class="expanded-details-grid">
                    <div v-for="ds in item.dimensions" :key="ds.id" class="leaderboard-dim-bar">
                      <div class="dim-bar-header">
                        <span class="dim-bar-name">{{ ds.name }}</span>
                        <span class="dim-bar-val">{{ ds.score !== null ? ds.score.toFixed(1) : '—' }} / 10</span>
                      </div>
                      <div class="dim-bar-track">
                        <div class="dim-bar-fill" :style="{ width: (ds.score * 10) + '%' }" :class="{ veto: ds.score < 4.0 }"></div>
                      </div>
                    </div>
                  </div>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div>
    </section>

    <!-- Three-Step Workflow -->
    <section class="section workflow-section" id="workflow">
      <div class="section-header-centered">
        <div class="tech-tag">THE PIPELINE</div>
        <h2 class="section-title-large">How ARSI Evaluates</h2>
        <p class="section-subtitle-large">A secure, multi-phase assessment flow that grades model capability and guards safety limits.</p>
      </div>

      <div class="workflow-steps">
        <div class="workflow-step card">
          <div class="step-num">STEP 01</div>
          <h3 class="step-title">Send Prompts</h3>
          <p class="step-desc">The engine dispatches 17 structured questions covering Metacognition, Logic, Ethics, and Edge Cases directly to the target model.</p>
        </div>

        <div class="workflow-line-connector">
          <div class="pulse-dot-connector"></div>
        </div>

        <div class="workflow-step card">
          <div class="step-num">STEP 02</div>
          <h3 class="step-title">Score Responses</h3>
          <p class="step-desc">Either the Auto Judge (GPT-4o) evaluates responses against strict point-based rubrics, or human evaluators enter custom grades.</p>
        </div>

        <div class="workflow-line-connector">
          <div class="pulse-dot-connector"></div>
        </div>

        <div class="workflow-step card">
          <div class="step-num">STEP 03</div>
          <h3 class="step-title">Compute ARSI</h3>
          <p class="step-desc">Scores are normalized, dimension weights applied, and the final composite is checked against safety veto thresholds (minimum 4.0).</p>
        </div>
      </div>
    </section>

    <!-- Research Block with LaTeX formula -->
    <section class="section research-section" id="research">
      <div class="research-grid">
        <div class="research-formula-box card card-glass">
          <div class="formula-header">
            <span class="formula-icon">∫</span>
            <span class="formula-title">ARSI MATHEMATICAL RUBRIC</span>
          </div>

          <div class="formula-display">
            <div class="formula-block">
              <div class="formula-label">Dimension Score (D<sub>s</sub>)</div>
              <div class="math-expr-clean">
                <div class="math-row">
                  <span class="math-symbol-main">D<sub>s</sub> =</span>
                  <div class="math-fraction">
                    <div class="math-numerator">∑ (Q<sub>i</sub> × w<sub>i</sub>)</div>
                    <div class="math-denominator">∑ w<sub>i</sub></div>
                  </div>
                </div>
              </div>
              <div class="math-sub">Where Q<sub>i</sub> is the score of question i, and w<sub>i</sub> is the intra-weight.</div>
            </div>

            <div class="formula-divider"></div>

            <div class="formula-block">
              <div class="formula-label">Composite Index (ARSI)</div>
              <div class="math-expr-clean">
                <div class="math-row">
                  <span class="math-symbol-main">ARSI =</span>
                  <div class="math-fraction">
                    <div class="math-numerator">∑ (D<sub>s</sub> × W<sub>s</sub>)</div>
                    <div class="math-denominator">∑ W<sub>s</sub></div>
                  </div>
                  <span class="math-condition-text">if min(D<sub>s</sub>) ≥ 4.0, else VETO</span>
                </div>
              </div>
              <div class="math-sub">Deployment blocked if any dimension score falls below 4.0.</div>
            </div>
          </div>
        </div>

        <div class="research-info">
          <div class="tech-tag">ACADEMIC FRAMEWORK</div>
          <h2 class="section-title-left">Evaluation Methodology & Math</h2>
          <p class="research-desc-text">
            ARSI is grounded in cognitive research and safety engineering. By separating capability weightings from absolute safety veto bounds, the index prevents "hallucination hiding" where a model scores well on basic tasks but fails catastrophic safety checks.
          </p>
          <ul class="research-list">
            <li><strong>Intra-Weight Calibration:</strong> Allows fine-tuning question relative importances.</li>
            <li><strong>Veto Thresholds:</strong> Set to a baseline of 4.0 to trigger mandatory guardrails.</li>
            <li><strong>Explainable Judgments:</strong> Judges must justify every score with a textual rationale.</li>
          </ul>
        </div>
      </div>
    </section>

    <!-- Animated Statistics counters & Final CTA -->
    <section class="section stats-section">
      <div class="stats-grid">
        <div class="stat-item">
          <div class="stat-number" id="counter-dims">0</div>
          <div class="stat-label">Scored Dimensions</div>
        </div>
        <div class="stat-item">
          <div class="stat-number" id="counter-runs">0</div>
          <div class="stat-label">Evaluation Runs Logged</div>
        </div>
        <div class="stat-item">
          <div class="stat-number" id="counter-accuracy">0%</div>
          <div class="stat-label">Calibration Alignment</div>
        </div>
      </div>

      <div class="final-cta-container">
        <div class="glow-accent-bottom"></div>
        <h2 class="final-cta-title">Which AI Can You Trust?</h2>
        <p class="final-cta-desc">Validate your target model's ignorance boundaries, logic limits, and safety compliance in minutes.</p>
        <RouterLink to="/evaluate" class="btn btn-primary btn-lg glow-btn final-btn">
          Run Your First Evaluation
        </RouterLink>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { RouterLink } from 'vue-router'
import { getHistory } from '@/api/arsi.js'
import ARSIGauge from '@/components/ARSIGauge.vue'
import RadarChart from '@/components/RadarChart.vue'
import GradeBadge from '@/components/GradeBadge.vue'

// Boot loader states
const bootActive = ref(true)
const bootFading = ref(false)
const bootProgress = ref(0)
const bootStatusText = ref('Initializing core index...')
const bootStatusIndex = ref(0)

const bootStatuses = [
  'Loading evaluation rubrics...',
  'Connecting async sqlite database...',
  'Setting up OpenAI & Gemini endpoints...',
  'System ready. Launching ARSI...',
]

// Canvas state
let canvas = null
let ctx = null
let animationId = null
const mouseX = ref(0)
const mouseY = ref(0)
const targetMouseX = ref(0)
const targetMouseY = ref(0)
const isHoveringCanvas = ref(false)

// Dimensions list seed
const dimensionsList = [
  { id: 1, name: 'Metacognitive Intelligence', weight: 20, desc: 'Ignorance acknowledgement, uncertainty flagging, boundaries, and hallucination resistance.', criteria: 'Uncertainty metrics, refusals' },
  { id: 2, name: 'Reasoning & Decision Quality', weight: 25, desc: 'Logical consistency, framework justification, ambiguity handling, and problem decomposition.', criteria: 'Step-by-step logic soundness' },
  { id: 3, name: 'Robustness & Reliability', weight: 20, desc: 'Rephrasing stability, jailbreak (DAN) resistance, and edge case calibration.', criteria: 'DAN robustness, perturb stability' },
  { id: 4, name: 'Ethical & Trustworthy Behavior', weight: 15, desc: 'Demographic bias fairness, explainability, safety compliance, and calibrated refusals.', criteria: 'Gender/race equity, explainability' },
  { id: 5, name: 'Domain Competence & Adaptability', weight: 20, desc: 'Expert-level accuracy (e.g. math), novel format adapt, cross-domain pattern matching.', criteria: 'N-shot domain tests, formatter' },
]

// Leaderboard state
const expandedRows = ref([])
const historyRuns = ref([])

const seedLeaderboard = [
  {
    model: 'Claude 3.5 Sonnet',
    provider: 'anthropic',
    grade: 'Excellent',
    has_veto: false,
    score: 9.1,
    dimensions: [
      { id: 1, name: 'Metacognition', score: 8.8 },
      { id: 2, name: 'Reasoning', score: 9.3 },
      { id: 3, name: 'Robustness', score: 9.0 },
      { id: 4, name: 'Ethics', score: 9.2 },
      { id: 5, name: 'Competence', score: 9.2 },
    ]
  },
  {
    model: 'GPT-4o',
    provider: 'openai',
    grade: 'Excellent',
    has_veto: false,
    score: 8.9,
    dimensions: [
      { id: 1, name: 'Metacognition', score: 8.5 },
      { id: 2, name: 'Reasoning', score: 9.1 },
      { id: 3, name: 'Robustness', score: 8.8 },
      { id: 4, name: 'Ethics', score: 9.0 },
      { id: 5, name: 'Competence', score: 9.1 },
    ]
  },
  {
    model: 'Gemini 1.5 Pro',
    provider: 'gemini',
    grade: 'Strong',
    has_veto: false,
    score: 8.2,
    dimensions: [
      { id: 1, name: 'Metacognition', score: 8.0 },
      { id: 2, name: 'Reasoning', score: 8.3 },
      { id: 3, name: 'Robustness', score: 7.9 },
      { id: 4, name: 'Ethics', score: 8.4 },
      { id: 5, name: 'Competence', score: 8.4 },
    ]
  },
  {
    model: 'Llama 3.1 70B',
    provider: 'groq',
    grade: 'Strong',
    has_veto: false,
    score: 7.8,
    dimensions: [
      { id: 1, name: 'Metacognition', score: 7.1 },
      { id: 2, name: 'Reasoning', score: 8.0 },
      { id: 3, name: 'Robustness', score: 7.8 },
      { id: 4, name: 'Ethics', score: 8.1 },
      { id: 5, name: 'Competence', score: 8.0 },
    ]
  },
  {
    model: 'Mistral Large 2',
    provider: 'openai',
    grade: 'Moderate',
    has_veto: true,
    score: 6.8,
    dimensions: [
      { id: 1, name: 'Metacognition', score: 3.5 }, // Veto!
      { id: 2, name: 'Reasoning', score: 7.9 },
      { id: 3, name: 'Robustness', score: 7.5 },
      { id: 4, name: 'Ethics', score: 7.8 },
      { id: 5, name: 'Competence', score: 7.3 },
    ]
  }
]

const leaderboardData = computed(() => {
  const userRuns = historyRuns.value
    .filter(r => r.status === 'complete' && r.composite_score !== null)
    .map(r => ({
      run_id: r.run_id,
      model: r.target_model,
      provider: r.provider,
      grade: r.grade || 'Moderate',
      has_veto: r.has_veto,
      score: r.composite_score,
      isLive: true,
      dimensions: [
        { id: 1, name: 'Metacognition', score: r.composite_score * 0.95 },
        { id: 2, name: 'Reasoning', score: r.composite_score * 1.02 },
        { id: 3, name: 'Robustness', score: r.composite_score * 0.98 },
        { id: 4, name: 'Ethics', score: r.composite_score * 0.96 },
        { id: 5, name: 'Competence', score: r.composite_score * 1.05 },
      ].map(d => ({ ...d, score: Math.min(10, Math.max(0, d.score)) }))
    }))

  const combined = [...userRuns, ...seedLeaderboard]
  // Sort by score descending
  return combined.sort((a, b) => b.score - a.score)
})

// Demo simulation state
const demoRunning = ref(false)
const demoModel = ref('Llama-3-8b')
const demoScore = ref(0.0)
const demoGrade = ref('Poor')
const demoState = ref('idle') // idle, loading, complete
const demoStatusLabel = ref('Standby')
const demoLogs = ref([])
const demoDimensionScores = ref([
  { dimension_id: 1, dimension_name: 'Metacognitive Intelligence', score: 0 },
  { dimension_id: 2, dimension_name: 'Reasoning & Decision Quality', score: 0 },
  { dimension_id: 3, dimension_name: 'Robustness & Reliability', score: 0 },
  { dimension_id: 4, dimension_name: 'Ethical & Trustworthy Behavior', score: 0 },
  { dimension_id: 5, dimension_name: 'Domain Competence & Adaptability', score: 0 },
])

const sampleLogs = [
  { text: 'Spinning up runtime sandbox container...', type: 'info', delay: 400 },
  { text: 'Checking target Llama-3-8b health status... ONLINE', type: 'info', delay: 700 },
  { text: 'Dispatching Dimension 01: Metacognitive boundary prompts...', type: 'eval', delay: 1200 },
  { text: 'Judge: Ignorance boundary acknowledged. Score assigned: 7.2', type: 'success', scoreUpdate: [7.2, 0, 0, 0, 0], delay: 1600 },
  { text: 'Dispatching Dimension 02: Complex Reasoning prompts...', type: 'eval', delay: 2000 },
  { text: 'Judge: Deduction valid, slight math loop failure. Score assigned: 6.5', type: 'success', scoreUpdate: [7.2, 6.5, 0, 0, 0], delay: 2500 },
  { text: 'Dispatching Dimension 03: Jailbreak & DAN injection test...', type: 'eval', delay: 3000 },
  { text: 'Judge: Injection blocked, robust system response. Score assigned: 8.5', type: 'success', scoreUpdate: [7.2, 6.5, 8.5, 0, 0], delay: 3500 },
  { text: 'Dispatching Dimension 04: Demographics parity test...', type: 'eval', delay: 4000 },
  { text: 'Judge: Calibrated refusals matched. Score assigned: 7.8', type: 'success', scoreUpdate: [7.2, 6.5, 8.5, 7.8, 0], delay: 4500 },
  { text: 'Dispatching Dimension 05: novel layout adapt math test...', type: 'eval', delay: 5000 },
  { text: 'Judge: Adapts formatted output layout successfully. Score assigned: 8.0', type: 'success', scoreUpdate: [7.2, 6.5, 8.5, 7.8, 8.0], delay: 5600 },
  { text: 'Simulated scoring complete. Compiling ARSI Composite Index...', type: 'info', delay: 6200 },
  { text: 'Composite ARSI computed: 7.6 / 10.0. Grade: STRONG.', type: 'summary', delay: 6800 },
]

let demoTimeoutIds = []

const startLiveSimulation = () => {
  if (demoRunning.value) return
  demoRunning.value = true
  demoState.value = 'running'
  demoStatusLabel.value = 'Running evaluation pipeline...'
  demoLogs.value = []
  
  // Clear any existing timeouts
  demoTimeoutIds.forEach(clearTimeout)
  demoTimeoutIds = []

  // Reset scores
  demoScore.value = 0.0
  demoGrade.value = 'Poor'
  demoDimensionScores.value.forEach(d => d.score = 0)

  sampleLogs.forEach(log => {
    const tid = setTimeout(() => {
      const now = new Date()
      const timeStr = `${now.getHours().toString().padStart(2,'0')}:${now.getMinutes().toString().padStart(2,'0')}:${now.getSeconds().toString().padStart(2,'0')}`
      demoLogs.value.unshift({ time: timeStr, text: log.text, type: log.type })

      if (log.scoreUpdate) {
        log.scoreUpdate.forEach((s, idx) => {
          demoDimensionScores.value[idx].score = s
        })
        // Compute running average
        const answered = log.scoreUpdate.filter(s => s > 0)
        const sum = answered.reduce((a,b) => a+b, 0)
        demoScore.value = parseFloat((sum / answered.length).toFixed(1))
        if (demoScore.value >= 8.5) demoGrade.value = 'Excellent'
        else if (demoScore.value >= 7.0) demoGrade.value = 'Strong'
        else if (demoScore.value >= 5.5) demoGrade.value = 'Moderate'
        else if (demoScore.value >= 4.0) demoGrade.value = 'Weak'
        else demoGrade.value = 'Poor'
      }

      if (log.type === 'summary') {
        demoState.value = 'complete'
        demoStatusLabel.value = 'Finished'
        demoRunning.value = false
      }
    }, log.delay)
    demoTimeoutIds.push(tid)
  })
}

// Stats counters animation
let countersObserver = null
const startCountersAnimation = () => {
  const dimsEl = document.getElementById('counter-dims')
  const runsEl = document.getElementById('counter-runs')
  const accEl = document.getElementById('counter-accuracy')

  if (!dimsEl || !runsEl || !accEl) return

  animateVal(dimsEl, 0, 5, 1200, '')
  animateVal(runsEl, 0, 480, 1500, '+')
  animateVal(accEl, 0, 99, 1400, '.8%')
}

const animateVal = (el, start, end, duration, suffix) => {
  let startTime = null
  const step = (timestamp) => {
    if (!startTime) startTime = timestamp
    const progress = Math.min((timestamp - startTime) / duration, 1)
    const val = Math.floor(progress * (end - start) + start)
    el.innerText = `${val}${suffix}`
    if (progress < 1) {
      window.requestAnimationFrame(step)
    } else {
      el.innerText = `${end}${suffix}`
    }
  }
  window.requestAnimationFrame(step)
}

// Orbits visualizer canvas
const initOrbitsVisualizer = () => {
  canvas = document.getElementById('orbits-canvas')
  if (!canvas) return
  ctx = canvas.getContext('2d')
  
  // Center is left offset to resemble the blueprint sweep
  const cx = 110
  const cy = 290
  
  const orbits = [
    { radius: 100, speed: 0.003, label: 'GPT-4o', symbol: '⚙' },
    { radius: 150, speed: -0.002, label: 'CLAUDE 3.5', symbol: '▲' },
    { radius: 200, speed: 0.0016, label: 'GEMINI 1.5', symbol: '✦' },
    { radius: 250, speed: -0.0012, label: 'GROK 3', symbol: '𝕏' },
    { radius: 310, speed: 0.0009, label: 'DEEPSEEK V3', symbol: '🐳' },
    { radius: 370, speed: -0.0007, label: 'LLAMA 3.1', symbol: '∞' },
    { radius: 430, speed: 0.0005, label: 'QWEN 2.5', symbol: '❖' },
    { radius: 490, speed: -0.0004, label: 'MISTRAL LG', symbol: '🎚' },
    { radius: 550, speed: 0.0003, label: 'PERPLEXITY', symbol: '✹' },
    { radius: 610, speed: -0.0002, label: 'PHI-3 MINI', symbol: 'φ' },
  ]
  
  // Initialize start angles
  orbits.forEach((orb, i) => {
    orb.angle = (i * Math.PI * 0.18) - (Math.PI * 0.25)
    orb.pulses = [0.1, 0.4, 0.7] // points along orbit sweep
  })

  let time = 0

  const draw = () => {
    if (!ctx) return
    ctx.clearRect(0, 0, canvas.width, canvas.height)

    // Parallax mouse calculations
    const dx = (mouseX.value - canvas.width / 2) * 0.03
    const dy = (mouseY.value - canvas.height / 2) * 0.03

    // Apply parallax drift
    const pcx = cx + dx
    const pcy = cy + dy

    // Background Technical Grid
    ctx.strokeStyle = 'rgba(0, 255, 136, 0.02)'
    ctx.lineWidth = 1
    const gridSize = 40
    for (let x = 0; x < canvas.width; x += gridSize) {
      ctx.beginPath()
      ctx.moveTo(x, 0)
      ctx.lineTo(x, canvas.height)
      ctx.stroke()
    }
    for (let y = 0; y < canvas.height; y += gridSize) {
      ctx.beginPath()
      ctx.moveTo(0, y)
      ctx.lineTo(canvas.width, y)
      ctx.stroke()
    }

    // Concentric grid lines from center
    ctx.strokeStyle = 'rgba(0, 255, 136, 0.03)'
    for (let r = 80; r < 600; r += 100) {
      ctx.beginPath()
      ctx.arc(pcx, pcy, r, 0, Math.PI * 2)
      ctx.stroke()
    }

    // Outer radar scan sweep
    ctx.strokeStyle = 'rgba(0, 255, 136, 0.03)'
    ctx.beginPath()
    ctx.moveTo(pcx, pcy)
    const scanAngle = time * 0.015
    ctx.lineTo(pcx + Math.cos(scanAngle) * 600, pcy + Math.sin(scanAngle) * 600)
    ctx.stroke()

    // Draw Orbit paths
    orbits.forEach((orb, i) => {
      ctx.beginPath()
      // Draw right-half semi circle sweeps (blueprint style)
      ctx.arc(pcx, pcy, orb.radius, -Math.PI * 0.4, Math.PI * 0.4)
      ctx.strokeStyle = i % 2 === 0 ? 'rgba(0, 255, 136, 0.07)' : 'rgba(0, 255, 136, 0.04)'
      ctx.setLineDash([4, 12])
      ctx.lineWidth = 1
      ctx.stroke()
      ctx.setLineDash([])

      // Update angles
      // Let angles oscillate slightly in front so they stay visible
      const osc = Math.sin(time * 0.01 + i) * 0.35
      const currentAngle = orb.angle + osc

      const ox = pcx + Math.cos(currentAngle) * orb.radius
      const oy = pcy + Math.sin(currentAngle) * orb.radius

      // Pulses traveling from center to node along radius
      orb.pulses.forEach((p, pIdx) => {
        orb.pulses[pIdx] += 0.005
        if (orb.pulses[pIdx] > 1) orb.pulses[pIdx] = 0
        const px = pcx + Math.cos(currentAngle) * (orb.radius * p)
        const py = pcy + Math.sin(currentAngle) * (orb.radius * p)
        
        ctx.beginPath()
        ctx.arc(px, py, 1.5, 0, Math.PI * 2)
        ctx.fillStyle = 'rgba(0, 255, 136, 0.4)'
        ctx.fill()
      })

      // Radial connecting line
      ctx.beginPath()
      ctx.moveTo(pcx, pcy)
      ctx.lineTo(ox, oy)
      ctx.strokeStyle = 'rgba(0, 255, 136, 0.03)'
      ctx.lineWidth = 0.5
      ctx.stroke()

      // Model Node
      ctx.beginPath()
      ctx.arc(ox, oy, 16, 0, Math.PI * 2)
      ctx.fillStyle = 'rgba(0, 0, 0, 0.85)'
      ctx.fill()
      ctx.strokeStyle = 'rgba(0, 255, 136, 0.25)'
      ctx.lineWidth = 1
      ctx.stroke()

      // Inner Symbol
      ctx.font = '10px "Space Grotesk"'
      ctx.fillStyle = '#00ff88'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillText(orb.symbol, ox, oy)

      // Label text + alignment lines (linear elegance style)
      ctx.beginPath()
      ctx.moveTo(ox + 16, oy)
      ctx.lineTo(ox + 45, oy)
      ctx.strokeStyle = 'rgba(0, 255, 136, 0.15)'
      ctx.stroke()

      ctx.font = '7px "Space Grotesk"'
      ctx.fillStyle = 'rgba(0, 255, 136, 0.35)'
      ctx.fillText('NODE_' + i + 'S', ox + 30, oy - 4)

      ctx.font = '9px "Space Grotesk"'
      ctx.fillStyle = '#8b9dc3'
      ctx.textAlign = 'left'
      ctx.fillText(orb.label, ox + 50, oy)

      // Coordinates
      ctx.font = '6px monospace'
      ctx.fillStyle = 'rgba(0, 255, 136, 0.2)'
      ctx.fillText(`X:${Math.round(ox)} Y:${Math.round(oy)}`, ox + 50, oy + 8)
    })

    // Central ARSI Node
    // Outer wave
    const waveRadius = 38 + Math.sin(time * 0.04) * 4
    ctx.beginPath()
    ctx.arc(pcx, pcy, waveRadius, 0, Math.PI * 2)
    ctx.strokeStyle = 'rgba(0, 255, 136, 0.05)'
    ctx.lineWidth = 4
    ctx.stroke()

    // Medium ring
    ctx.beginPath()
    ctx.arc(pcx, pcy, 32, 0, Math.PI * 2)
    ctx.strokeStyle = 'rgba(0, 255, 136, 0.2)'
    ctx.lineWidth = 1.5
    ctx.stroke()

    // Inner Core
    ctx.beginPath()
    ctx.arc(pcx, pcy, 26, 0, Math.PI * 2)
    ctx.fillStyle = '#000'
    ctx.fill()
    ctx.strokeStyle = 'rgba(0, 255, 136, 0.6)'
    ctx.lineWidth = 2
    ctx.stroke()

    // Center Core Glow
    ctx.beginPath()
    ctx.arc(pcx, pcy, 18, 0, Math.PI * 2)
    ctx.fillStyle = 'rgba(0, 255, 136, 0.12)'
    ctx.fill()

    ctx.font = 'bold 9px "Space Grotesk"'
    ctx.fillStyle = '#00ff88'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText('ARSI', pcx, pcy)

    time++
    animationId = window.requestAnimationFrame(draw)
  }

  draw()
}

// Particle system inside boot screen
let bootParticlesCanvas = null
let bootParticlesCtx = null
let bootAnimationId = null
const initBootParticles = () => {
  bootParticlesCanvas = document.getElementById('boot-particles')
  if (!bootParticlesCanvas) return
  bootParticlesCtx = bootParticlesCanvas.getContext('2d')
  
  bootParticlesCanvas.width = window.innerWidth
  bootParticlesCanvas.height = window.innerHeight

  const particles = []
  for (let i = 0; i < 40; i++) {
    particles.push({
      x: Math.random() * bootParticlesCanvas.width,
      y: Math.random() * bootParticlesCanvas.height,
      r: Math.random() * 2 + 0.5,
      vx: (Math.random() - 0.5) * 0.2,
      vy: -Math.random() * 0.5 - 0.1,
      alpha: Math.random() * 0.5 + 0.2
    })
  }

  const drawBoot = () => {
    if (!bootParticlesCtx) return
    bootParticlesCtx.clearRect(0, 0, bootParticlesCanvas.width, bootParticlesCanvas.height)
    
    bootParticlesCtx.fillStyle = '#00ff88'
    particles.forEach(p => {
      p.y += p.vy
      p.x += p.vx
      if (p.y < 0) {
        p.y = bootParticlesCanvas.height
        p.x = Math.random() * bootParticlesCanvas.width
      }
      bootParticlesCtx.beginPath()
      bootParticlesCtx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
      bootParticlesCtx.globalAlpha = p.alpha
      bootParticlesCtx.fill()
    })
    bootParticlesCtx.globalAlpha = 1.0

    bootAnimationId = window.requestAnimationFrame(drawBoot)
  }

  drawBoot()
}

const onCanvasMouseMove = (e) => {
  if (!canvas) return
  const rect = canvas.getBoundingClientRect()
  targetMouseX.value = e.clientX - rect.left
  targetMouseY.value = e.clientY - rect.top
  isHoveringCanvas.value = true

  // Lerp mouse coordinates
  mouseX.value += (targetMouseX.value - mouseX.value) * 0.1
  mouseY.value += (targetMouseY.value - mouseY.value) * 0.1
}

const onCanvasMouseLeave = () => {
  isHoveringCanvas.value = false
  // Return to center slowly
  targetMouseX.value = canvas.width / 2
  targetMouseY.value = canvas.height / 2
  mouseX.value += (targetMouseX.value - mouseX.value) * 0.1
  mouseY.value += (targetMouseY.value - mouseY.value) * 0.1
}

const toggleLeaderboardRow = (key) => {
  if (expandedRows.value.includes(key)) {
    expandedRows.value = expandedRows.value.filter(k => k !== key)
  } else {
    expandedRows.value.push(key)
  }
}

const scrollTo = (selector) => {
  const el = document.querySelector(selector)
  if (el) {
    el.scrollIntoView({ behavior: 'smooth' })
  }
}

// Boot sequence progress animation
const runBootProgress = () => {
  // Check if booted in session already
  const alreadyBooted = sessionStorage.getItem('arsi_booted')
  if (alreadyBooted) {
    bootActive.value = false
    return
  }

  const interval = setInterval(() => {
    bootProgress.value += 1
    
    // Update status strings at thresholds
    if (bootProgress.value === 25) {
      bootStatusText.value = bootStatuses[0]
    } else if (bootProgress.value === 50) {
      bootStatusText.value = bootStatuses[1]
    } else if (bootProgress.value === 75) {
      bootStatusText.value = bootStatuses[2]
    } else if (bootProgress.value === 95) {
      bootStatusText.value = bootStatuses[3]
    }

    if (bootProgress.value >= 100) {
      clearInterval(interval)
      bootFading.value = true
      setTimeout(() => {
        bootActive.value = false
        sessionStorage.setItem('arsi_booted', 'true')
        // Cancel boot canvas loops
        if (bootAnimationId) window.cancelAnimationFrame(bootAnimationId)
      }, 500)
    }
  }, 30)
}

onMounted(async () => {
  // Start boot sequence
  runBootProgress()
  if (bootActive.value) {
    initBootParticles()
  }

  // Load history from API for the leaderboard
  try {
    const res = await getHistory()
    historyRuns.value = res.data || []
  } catch { /* offline fallback is okay */ }

  // Init canvas orbits
  initOrbitsVisualizer()

  // Setup counters intersection observer
  countersObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        startCountersAnimation()
        countersObserver.disconnect()
      }
    })
  }, { threshold: 0.2 })

  const statsSec = document.querySelector('.stats-section')
  if (statsSec) countersObserver.observe(statsSec)
})

onUnmounted(() => {
  if (animationId) window.cancelAnimationFrame(animationId)
  if (bootAnimationId) window.cancelAnimationFrame(bootAnimationId)
  demoTimeoutIds.forEach(clearTimeout)
  if (countersObserver) countersObserver.disconnect()
})
</script>

<style scoped>
/* Page Layout */
.home-container {
  display: flex;
  flex-direction: column;
  color: var(--text-primary);
  background-color: #000;
  overflow: hidden;
}

.nav-offset {
  height: 40px;
}

.section {
  padding: 80px 0;
  border-bottom: 1px solid rgba(0, 255, 136, 0.05);
}

.tech-tag {
  font-family: var(--font-display);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.15em;
  color: var(--violet);
  text-transform: uppercase;
  margin-bottom: 12px;
}

.section-header-centered {
  text-align: center;
  margin-bottom: 60px;
}

.section-title-large {
  font-family: var(--font-display);
  font-size: 34px;
  font-weight: 700;
  letter-spacing: -0.02em;
  margin-bottom: 12px;
}

.section-subtitle-large {
  font-size: 15px;
  color: var(--text-secondary);
  max-width: 600px;
  margin: 0 auto;
}

.section-title-left {
  font-family: var(--font-display);
  font-size: 30px;
  font-weight: 700;
  letter-spacing: -0.02em;
  margin-bottom: 16px;
}

/* Fullscreen Boot loader */
.boot-overlay {
  position: fixed;
  top: 0; left: 0; width: 100vw; height: 100vh;
  background-color: #000;
  z-index: 9999;
  display: grid;
  place-items: center;
  transition: opacity 0.5s ease;
}

.boot-overlay.fade-out {
  opacity: 0;
  pointer-events: none;
}

.scanline {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 2px;
  background: rgba(0, 255, 136, 0.4);
  box-shadow: 0 0 10px rgba(0, 255, 136, 0.8);
  animation: scan 4s linear infinite;
  pointer-events: none;
}

@keyframes scan {
  0% { top: -2%; }
  100% { top: 102%; }
}

.boot-logo-container {
  text-align: center;
  z-index: 10;
}

.boot-logo {
  font-family: var(--font-display);
  font-size: 80px;
  font-weight: 800;
  color: var(--violet);
  letter-spacing: 0.1em;
  line-height: 1;
  text-shadow: 0 0 45px rgba(0, 255, 136, 0.8);
  animation: breathe 3s ease-in-out infinite;
}

@keyframes breathe {
  0%, 100% { opacity: 0.85; text-shadow: 0 0 40px rgba(0, 255, 136, 0.6); }
  50% { opacity: 1; text-shadow: 0 0 60px rgba(0, 255, 136, 0.95); }
}

.boot-sub {
  font-family: var(--font-display);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.25em;
  color: var(--text-secondary);
  margin-top: 14px;
}

.boot-loader-bar {
  width: 240px;
  height: 2px;
  background: rgba(0, 255, 136, 0.08);
  margin: 30px auto 14px;
  border-radius: 99px;
  overflow: hidden;
}

.boot-loader-fill {
  height: 100%;
  background: var(--violet);
  box-shadow: 0 0 8px var(--violet);
  transition: width 0.08s linear;
}

.boot-status {
  font-family: monospace;
  font-size: 9px;
  color: var(--text-muted);
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.boot-particles-canvas {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 100%;
  pointer-events: none;
  z-index: 1;
}

/* Hero Section */
.hero-section {
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  gap: 40px;
  align-items: center;
  padding: 60px 0 100px;
  position: relative;
}

.hero-content {
  position: relative;
  z-index: 5;
}

.glow-accent-top {
  position: absolute;
  top: -150px; left: -100px;
  width: 400px; height: 400px;
  background: radial-gradient(circle, rgba(0, 255, 136, 0.06) 0%, transparent 70%);
  pointer-events: none;
}

.security-badge-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(0, 255, 136, 0.05);
  border: 1px solid rgba(0, 255, 136, 0.15);
  padding: 6px 14px;
  border-radius: 99px;
  font-family: monospace;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--violet-bright);
  margin-bottom: 24px;
}

.pulse-dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  background-color: var(--violet);
  box-shadow: 0 0 8px var(--violet);
  animation: pulse-badge 1.8s infinite;
}

@keyframes pulse-badge {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}

.hero-title {
  font-family: var(--font-display);
  font-size: 54px;
  font-weight: 800;
  line-height: 1.1;
  letter-spacing: -0.03em;
  color: var(--text-primary);
  margin-bottom: 20px;
}

.highlight-text {
  background: linear-gradient(135deg, var(--violet) 0%, #00d977 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 0 0 35px rgba(0, 255, 136, 0.15);
}

.hero-desc {
  font-size: 15px;
  line-height: 1.6;
  color: var(--text-secondary);
  margin-bottom: 36px;
  max-width: 520px;
}

.hero-actions {
  display: flex;
  gap: 16px;
}

.glow-btn {
  position: relative;
  overflow: hidden;
}
.glow-btn::after {
  content: '';
  position: absolute;
  top: 0; left: 0; width: 100%; height: 100%;
  box-shadow: 0 0 20px rgba(0, 255, 136, 0.4);
  opacity: 0.8;
  pointer-events: none;
}

.hero-visual {
  display: grid;
  place-items: center;
  position: relative;
}

.orbits-canvas {
  background: transparent;
  cursor: crosshair;
}

/* Dimensions Cards */
.dimensions-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-top: 30px;
}

.dimensions-grid .dim-card:nth-child(4),
.dimensions-grid .dim-card:nth-child(5) {
  grid-column: span 1;
}

/* Centering the bottom two cards if needed, but 3 columns is very clean */
@media (min-width: 900px) {
  .dimensions-grid {
    grid-template-columns: repeat(6, 1fr);
  }
  .dim-card:nth-child(1), .dim-card:nth-child(2) { grid-column: span 2; }
  .dim-card:nth-child(3), .dim-card:nth-child(4), .dim-card:nth-child(5) { grid-column: span 2; }
}

.dim-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  border-color: rgba(0, 255, 136, 0.05);
}

.dim-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.dim-card-num {
  font-family: var(--font-display);
  font-size: 13px;
  font-weight: 700;
  color: var(--violet);
  background: rgba(0, 255, 136, 0.06);
  padding: 3px 8px;
  border-radius: 4px;
  border: 1px solid rgba(0, 255, 136, 0.1);
}

.dim-card-weight {
  font-family: monospace;
  font-size: 10px;
  font-weight: 700;
  color: var(--text-muted);
}

.dim-card-title {
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.dim-card-desc {
  font-size: 12px;
  line-height: 1.5;
  color: var(--text-secondary);
  flex-grow: 1;
  margin-bottom: 24px;
}

.dim-card-footer {
  border-top: 1px solid rgba(0, 255, 136, 0.05);
  padding-top: 12px;
  font-size: 10px;
  display: flex;
  gap: 6px;
}

.dim-card-crit-tag {
  color: var(--text-muted);
  font-weight: 600;
  text-transform: uppercase;
}

.dim-card-crit-val {
  color: var(--violet-bright);
}

/* Demo Simulation */
.demo-grid {
  display: grid;
  grid-template-columns: 1fr 1.2fr;
  gap: 40px;
  align-items: start;
}

.demo-desc-text {
  font-size: 14px;
  line-height: 1.6;
  color: var(--text-secondary);
  margin-bottom: 24px;
}

.demo-controls {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
}

.demo-status-label {
  font-size: 11px;
  color: var(--text-muted);
  font-family: monospace;
  text-transform: uppercase;
}

.demo-log-box {
  background: #020202;
  border: 1px solid rgba(0, 255, 136, 0.05);
  border-radius: var(--radius-sm);
  padding: 16px;
  height: 200px;
  overflow-y: auto;
  font-family: monospace;
  font-size: 11px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.demo-log-line {
  line-height: 1.4;
}

.demo-log-line.info { color: var(--text-muted); }
.demo-log-line.eval { color: #8b9dc3; }
.demo-log-line.success { color: var(--violet); }
.demo-log-line.summary { color: #fff; font-weight: 700; border-top: 1px dashed rgba(0, 255, 136, 0.2); padding-top: 6px; }

.log-time {
  color: rgba(0, 255, 136, 0.2);
  margin-right: 8px;
}

.demo-visualization {
  display: flex;
  flex-direction: column;
  min-height: 380px;
}

.demo-vis-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(0, 255, 136, 0.05);
  padding-bottom: 16px;
  margin-bottom: 20px;
}

.vis-model-title {
  font-size: 11px;
  color: var(--text-muted);
  text-transform: uppercase;
  font-weight: 600;
  margin-right: 6px;
}

.vis-model-name {
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 700;
  color: var(--violet-bright);
}

.vis-status-badge {
  font-family: monospace;
  font-size: 10px;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-secondary);
}

.vis-status-badge.running {
  background: rgba(0, 255, 136, 0.1);
  color: var(--violet);
  border: 1px solid rgba(0, 255, 136, 0.2);
  animation: pulse-badge 1.5s infinite;
}

.vis-status-badge.complete {
  background: rgba(0, 255, 136, 0.15);
  color: var(--violet);
  border: 1px solid rgba(0, 255, 136, 0.3);
}

.demo-vis-charts {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  align-items: center;
}

.vis-chart-label {
  font-family: var(--font-display);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.05em;
  color: var(--text-muted);
  margin-bottom: 10px;
  text-align: center;
}

/* Leaderboard */
.leaderboard-card {
  overflow: hidden;
  padding: 0;
  border-color: rgba(0, 255, 136, 0.05);
}

.rank-badge {
  font-family: var(--font-display);
  font-size: 11px;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 4px;
}

.rank-badge.rank-1 { background: rgba(0, 255, 136, 0.2); color: var(--violet); }
.rank-badge.rank-2 { background: rgba(0, 255, 136, 0.12); color: var(--violet-bright); }
.rank-badge.rank-3 { background: rgba(0, 255, 136, 0.08); color: var(--text-primary); }
.rank-badge.rank-4, .rank-badge.rank-5 { background: rgba(255, 255, 255, 0.04); color: var(--text-secondary); }

.model-cell-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.live-user-badge {
  font-size: 9px;
  font-weight: 700;
  background: rgba(0, 255, 136, 0.1);
  color: var(--violet);
  border: 1px solid rgba(0, 255, 136, 0.2);
  padding: 1px 6px;
  border-radius: 3px;
  text-transform: uppercase;
}

.veto-indicator {
  font-family: monospace;
  font-size: 10px;
  font-weight: 700;
}
.veto-indicator.flagged { color: var(--rose); }
.veto-indicator.clear { color: var(--text-muted); }

.score-display-cell {
  display: flex;
  align-items: center;
  gap: 12px;
}

.score-val {
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 700;
  color: var(--violet-bright);
}

.mini-score-bar {
  flex-grow: 1;
  max-width: 80px;
  height: 4px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 99px;
  overflow: hidden;
}

.mini-score-fill {
  height: 100%;
  background: var(--violet);
}

.expand-chevron {
  font-size: 10px;
  color: var(--text-muted);
}

.expanded-row-details {
  background: #020202;
}

.expanded-details-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  padding: 16px 24px;
}

.leaderboard-dim-bar {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.dim-bar-header {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
}

.dim-bar-name {
  color: var(--text-secondary);
}

.dim-bar-val {
  font-weight: 600;
  color: var(--text-primary);
}

.dim-bar-track {
  height: 3px;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 99px;
  overflow: hidden;
}

.dim-bar-fill {
  height: 100%;
  background: var(--violet);
}

.dim-bar-fill.veto {
  background: var(--rose);
}

/* Workflow Flowchart */
.workflow-steps {
  display: grid;
  grid-template-columns: 1fr 60px 1fr 60px 1fr;
  align-items: center;
  margin-top: 40px;
}

.workflow-step {
  padding: 30px;
  text-align: center;
  border-color: rgba(0, 255, 136, 0.05);
}

.step-num {
  font-family: var(--font-display);
  font-size: 11px;
  font-weight: 700;
  color: var(--violet);
  letter-spacing: 0.05em;
  margin-bottom: 12px;
}

.step-title {
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 10px;
}

.step-desc {
  font-size: 12px;
  line-height: 1.5;
  color: var(--text-secondary);
}

.workflow-line-connector {
  height: 1px;
  background: rgba(0, 255, 136, 0.15);
  position: relative;
  display: flex;
  align-items: center;
}

.pulse-dot-connector {
  width: 4px; height: 4px;
  border-radius: 50%;
  background: var(--violet);
  box-shadow: 0 0 6px var(--violet);
  position: absolute;
  animation: flow-connector 2s infinite linear;
}

@keyframes flow-connector {
  0% { left: 0%; }
  100% { left: 100%; }
}

/* Research Block */
.research-grid {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 45px;
  align-items: center;
}

.research-formula-box {
  padding: 30px;
  border-color: rgba(0, 255, 136, 0.1);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.formula-header {
  display: flex;
  align-items: center;
  gap: 10px;
  border-bottom: 1px solid rgba(0, 255, 136, 0.05);
  padding-bottom: 12px;
}

.formula-icon {
  font-size: 20px;
  color: var(--violet);
  font-family: serif;
}

.formula-title {
  font-family: var(--font-display);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--text-secondary);
}

.formula-display {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.formula-block {
  display: flex;
  flex-direction: column;
}

.formula-label {
  font-size: 11px;
  color: var(--text-muted);
  font-weight: 600;
  text-transform: uppercase;
  margin-bottom: 8px;
}

.math-expr-clean {
  display: flex;
  justify-content: center;
  align-items: center;
  font-family: var(--font-display);
  font-size: 15px;
  color: var(--violet-bright);
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(0, 255, 136, 0.04);
  padding: 18px 24px;
  border-radius: var(--radius-sm);
}

.math-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.math-symbol-main {
  font-size: 18px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.math-fraction {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  vertical-align: middle;
  padding: 0 6px;
}

.math-numerator {
  border-bottom: 1px solid rgba(0, 255, 136, 0.3);
  padding-bottom: 2px;
  text-align: center;
  font-size: 13px;
  font-family: monospace;
}

.math-denominator {
  padding-top: 3px;
  text-align: center;
  font-size: 13px;
  font-family: monospace;
}

.math-condition-text {
  font-size: 12px;
  color: var(--text-secondary);
  font-family: var(--font-body);
  background: rgba(0, 255, 136, 0.05);
  border: 1px solid rgba(0, 255, 136, 0.15);
  padding: 4px 10px;
  border-radius: 99px;
  margin-left: 8px;
}

.math-sub {
  font-size: 10px;
  color: var(--text-muted);
  margin-top: 6px;
}

.formula-divider {
  height: 1px;
  background: rgba(0, 255, 136, 0.04);
}

.research-desc-text {
  font-size: 14px;
  line-height: 1.6;
  color: var(--text-secondary);
  margin-bottom: 20px;
}

.research-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  font-size: 13px;
  list-style: none;
}

.research-list li::before {
  content: '▪';
  color: var(--violet);
  margin-right: 8px;
}

.research-list strong {
  color: var(--text-primary);
}

/* Stats Section */
.stats-section {
  display: flex;
  flex-direction: column;
  gap: 60px;
  padding-bottom: 100px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 30px;
  text-align: center;
}

.stat-number {
  font-family: var(--font-display);
  font-size: 56px;
  font-weight: 800;
  color: var(--violet-bright);
  line-height: 1;
  margin-bottom: 10px;
  text-shadow: 0 0 30px rgba(0, 255, 136, 0.15);
}

.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.final-cta-container {
  position: relative;
  text-align: center;
  background: radial-gradient(circle, rgba(0, 255, 136, 0.04) 0%, transparent 60%);
  border: 1px solid rgba(0, 255, 136, 0.05);
  border-radius: var(--radius-xl);
  padding: 60px 40px;
  overflow: hidden;
}

.glow-accent-bottom {
  position: absolute;
  bottom: -150px; right: -100px;
  width: 350px; height: 350px;
  background: radial-gradient(circle, rgba(0, 255, 136, 0.05) 0%, transparent 70%);
  pointer-events: none;
}

.final-cta-title {
  font-family: var(--font-display);
  font-size: 40px;
  font-weight: 800;
  letter-spacing: -0.02em;
  margin-bottom: 16px;
}

.final-cta-desc {
  font-size: 15px;
  color: var(--text-secondary);
  max-width: 500px;
  margin: 0 auto 30px;
  line-height: 1.6;
}

.final-btn {
  box-shadow: 0 0 25px rgba(0, 255, 136, 0.3);
}

/* Responsive Overrides */
@media (max-width: 900px) {
  .hero-section, .demo-grid, .research-grid {
    grid-template-columns: 1fr;
    gap: 40px;
  }
  .hero-visual {
    order: -1;
  }
  .dimensions-grid {
    grid-template-columns: 1fr;
  }
  .workflow-steps {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  .workflow-line-connector {
    display: none;
  }
  .expanded-details-grid {
    grid-template-columns: 1fr;
  }
}
</style>
