import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// ── Dimensions & Weights ──────────────────────────────────────────────────────

export const getDimensions = () => api.get('/dimensions')
export const getWeights = () => api.get('/weights')
export const updateWeights = (weights) => api.put('/weights', { weights })

// ── Evaluation Runs ───────────────────────────────────────────────────────────

export const startEvaluation = (payload) => api.post('/evaluate/run', payload)
export const getEvaluation = (runId) => api.get(`/evaluate/${runId}`)
export const getHistory = () => api.get('/evaluate/history')
export const submitScore = (payload) => api.post('/evaluate/score', payload)

// ── ARSI Result ───────────────────────────────────────────────────────────────

export const getARSIResult = (runId) => api.get(`/arsi/${runId}`)

// ── Health ────────────────────────────────────────────────────────────────────

export const healthCheck = () => api.get('/health')

export default api
