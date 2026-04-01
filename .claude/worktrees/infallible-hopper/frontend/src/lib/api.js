import axios from 'axios'

// In dev (Vite), proxy strips /api prefix → FastAPI gets /route
// In production (served by FastAPI directly), no prefix needed
const BASE = import.meta.env.DEV ? '/api' : ''

const api = axios.create({
  baseURL: BASE,
  timeout: 30000
})

export const computeChart = (data) => api.post('/chart/compute', data).then(r => r.data)
export const getChart = (sessionId) => api.get(`/chart/${sessionId}`).then(r => r.data)
export const getSessionState = (sessionId) => api.get(`/session/${sessionId}/state`).then(r => r.data)
export const saveObservableProfile = (data) => api.post('/profile/observable', data).then(r => r.data)
export const addTimelineEvent = (data) => api.post('/timeline/event', data).then(r => r.data)
export const swipePattern = (data) => api.post('/patterns/swipe', data).then(r => r.data)
export const getPatternCards = () => api.get('/patterns/cards').then(r => r.data)
export const getGeneratedPatterns = (sessionId) =>
  api.get('/patterns/generated', { params: { session_id: sessionId }, timeout: 60000 }).then(r => r.data)
export const listPredictions = (sessionId) => api.get('/predictions/list', { params: { session_id: sessionId } }).then(r => r.data)
export const generatePrediction = (sessionId) => api.post('/predictions/generate', null, { params: { session_id: sessionId } }).then(r => r.data)
export const recordOutcome = (predId, data, sessionId) => api.post(`/predictions/${predId}/outcome`, data, { params: { session_id: sessionId } }).then(r => r.data)
export const researchYoga = (yogaId, sessionId) => api.get(`/research/${yogaId}`, { params: { session_id: sessionId } }).then(r => r.data)
export const addFamilyChart = (data) => api.post('/family/add-chart', data).then(r => r.data)
export const getSimilarCharts = (sessionId) => api.get('/nadi/similar-charts', { params: { session_id: sessionId } }).then(r => r.data)

// ── New agentic analysis flows ──────────────────────────────────────────────
export const getActiveIndicators = (sessionId) =>
  api.get(`/analysis/indicators/${sessionId}`).then(r => r.data)

export const generateProbes = (sessionId, opts = {}) =>
  api.post(`/analysis/probes/${sessionId}`, opts).then(r => r.data)

export const recordProbeAnswer = (sessionId, data) =>
  api.post(`/analysis/probe-answer/${sessionId}`, data).then(r => r.data)

export const researchPattern = (sessionId, eventType, doWebSearch = false) =>
  api.post(`/analysis/research/${sessionId}`, { event_type: eventType, do_web_search: doWebSearch }).then(r => r.data)

export const rectifyBirthTime = (sessionId, extraEvents = []) =>
  api.post(`/analysis/rectify/${sessionId}`, { extra_events: extraEvents }).then(r => r.data)
