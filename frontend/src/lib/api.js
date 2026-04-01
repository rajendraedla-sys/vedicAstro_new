import axios from 'axios'

// In dev (Vite), uses /api prefix. In production, nginx proxies specific paths.
const BASE = ''

const api = axios.create({
  baseURL: BASE,
  timeout: 180000  // 3 minutes for intelligent report generation
})

// ── Core Chart & Session ─────────────────────────────────────────────────────
export const computeChart = (data) => api.post('/chart/compute', data).then(r => r.data)
export const getChart = (sessionId) => api.get(`/chart/${sessionId}`).then(r => r.data)
export const getSessionState = (sessionId) => api.get(`/session/${sessionId}/state`).then(r => r.data)
export const getDashaTable = (data) => api.post('/api/chart/dasha-table', data).then(r => r.data)
export const exportChartData = (data) => api.post('/api/chart/export', data).then(r => r.data)
export const generateLifeReport = (data) => api.post('/api/horoscope/report/life', data, { timeout: 300000 }).then(r => r.data)  // 5 min timeout for two-stage report
export const submitPredictionFeedback = (data) => api.post('/api/feedback/prediction', data).then(r => r.data)
export const getFeedbackStats = (chartId) => api.get(`/api/feedback/stats/${chartId}`).then(r => r.data)
export const authLinkEmail = (data) => api.post('/auth/link', data).then(r => r.data)
export const authLookupEmail = (data) => api.post('/auth/lookup', data).then(r => r.data)
export const authLoadSession = (sessionId) => api.get(`/auth/session/${sessionId}/load`).then(r => r.data)
export const authDeleteSession = (sessionId, email) => api.delete(`/auth/session/${sessionId}`, { data: { email } }).then(r => r.data)
export const translateText = (data) => api.post('/api/translate', data, { timeout: 60000 }).then(r => r.data)
export const translateReport = (data) => api.post('/api/translate/report', data, { timeout: 300000 }).then(r => r.data)
export const saveObservableProfile = (data) => api.post('/profile/observable', data).then(r => r.data)
export const addTimelineEvent = (data) => api.post('/timeline/event', data).then(r => r.data)

// ── Predictions ──────────────────────────────────────────────────────────────
export const listPredictions = (sessionId) => api.get('/predictions/list', { params: { session_id: sessionId } }).then(r => r.data)
export const generatePrediction = (sessionId) => api.post('/predictions/generate', null, { params: { session_id: sessionId } }).then(r => r.data)
export const recordOutcome = (predId, data, sessionId) => api.post(`/predictions/${predId}/outcome`, data, { params: { session_id: sessionId } }).then(r => r.data)

// ── Research & Family ────────────────────────────────────────────────────────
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

// ── Deep Matrix ML System ───────────────────────────────────────────────────

// Event Collection
export const getEventCategories = () =>
  api.get('/events/categories').then(r => r.data)

export const getEventFormSchema = (category) =>
  api.get(`/events/schema/${category}`).then(r => r.data)

export const createEvent = (userId, eventData) =>
  api.post(`/events/?user_id=${userId}`, eventData).then(r => r.data)

export const getUserEvents = (userId, category = null, page = 1) => {
  const params = { page }
  if (category) params.category = category
  return api.get(`/events/user/${userId}`, { params }).then(r => r.data)
}

export const getChartEvents = (chartId) =>
  api.get(`/events/chart/${chartId}`).then(r => r.data)

export const batchImportEvents = (userId, chartId, events) =>
  api.post(`/events/batch-import?user_id=${userId}`, { chart_id: chartId, events }).then(r => r.data)

export const getEventStatistics = (userId = null) => {
  const params = userId ? { user_id: userId } : {}
  return api.get('/events/statistics/summary', { params }).then(r => r.data)
}

// Predictions & Forecast (Deep Matrix)
export const generateForecast = (sessionId, years = 10) =>
  api.post(`/api/deep-matrix/forecast/generate?session_id=${sessionId}&years=${years}`).then(r => r.data)

export const getDeepMatrixStatus = () =>
  api.get('/deep-matrix/status').then(r => r.data)

// Feedback (Deep Matrix) — now uses /api/feedback/prediction (see line 18-19)

// ── Intelligent Feedback System ─────────────────────────────────────────────

// Get full intelligent feedback session
export const getIntelligentFeedbackSession = (sessionId) =>
  api.get(`/intelligent-feedback/session/${sessionId}`).then(r => r.data)

// Get lagna physical traits for verification
export const getLagnaTraits = (lagna) =>
  api.get(`/intelligent-feedback/lagna-traits/${lagna}`).then(r => r.data)

// Submit a feedback response (lagna, age, dasha probes)
export const submitFeedbackResponse = (data) =>
  api.post('/intelligent-feedback/response', data).then(r => r.data)

// Get human-readable predictions
export const getIntelligentPredictions = (sessionId, topic = 'all') =>
  api.get(`/intelligent-feedback/predictions/${sessionId}`, { params: { topic } }).then(r => r.data)

// Get topic-specific forecast
export const getIntelligentForecast = (sessionId, topic) =>
  api.get(`/intelligent-feedback/forecast/${sessionId}`, { params: { topic } }).then(r => r.data)

// Get dasha-based probes
export const getDashaProbes = (sessionId, limit = 6) =>
  api.get(`/intelligent-feedback/dasha-probes/${sessionId}`, { params: { limit } }).then(r => r.data)

// Get age-based probes
export const getAgeProbes = (sessionId, limit = 8) =>
  api.get(`/intelligent-feedback/age-probes/${sessionId}`, { params: { limit } }).then(r => r.data)

// ── Retrospective Validation API ────────────────────────────────────────────

// Submit a past life event for validation
export const submitRetrospectiveEvent = (data) =>
  api.post('/api/intelligent-feedback/retrospective/event', data).then(r => r.data)

// Get validation summary for a session
export const getRetrospectiveSummary = (sessionId) =>
  api.get(`/api/intelligent-feedback/retrospective/summary/${sessionId}`).then(r => r.data)

// Get dasha running at a specific age
export const getDashaAtAge = (sessionId, age) =>
  api.get(`/api/intelligent-feedback/retrospective/dasha-at-age/${sessionId}`, { params: { age } }).then(r => r.data)

// Get available event categories
export const getEventCategoriesRetro = () =>
  api.get('/api/intelligent-feedback/retrospective/categories').then(r => r.data)

// Clear retrospective session
export const clearRetrospectiveSession = (sessionId) =>
  api.delete(`/api/intelligent-feedback/retrospective/session/${sessionId}`).then(r => r.data)

// ── Nadi Session API (unified from nadiApi.js) ─────────────────────────────

export const startNadiSession = (data) =>
  api.post('/nadi/session/start', data).then(r => r.data)

export const verifyLagna = (sessionId, responses) =>
  api.post('/nadi/session/verify-lagna', { session_id: sessionId, responses }).then(r => r.data)

export const submitProfile = (sessionId, profile) =>
  api.post('/nadi/session/profile', { session_id: sessionId, ...profile }).then(r => r.data)

export const addNadiEvent = (sessionId, event) =>
  api.post('/nadi/session/event', { session_id: sessionId, ...event }).then(r => r.data)

export const getNadiPatterns = (sessionId) =>
  api.get('/nadi/session/patterns', { params: { session_id: sessionId } }).then(r => r.data)

export const getNadiPredictions = (sessionId) =>
  api.get('/nadi/session/predictions', { params: { session_id: sessionId } }).then(r => r.data)

export const submitNadiFeedback = (sessionId, predictionId, outcome, notes) =>
  api.post('/nadi/session/feedback', {
    session_id: sessionId,
    prediction_id: predictionId,
    outcome,
    notes
  }).then(r => r.data)

export const getNadiSessionState = (sessionId) =>
  api.get(`/nadi/session/${sessionId}`).then(r => r.data)

export const recalculateEvents = (sessionId) =>
  api.post('/nadi/session/recalculate-events', { session_id: sessionId }).then(r => r.data)

// ── Unified Chat API (Conversational AI Brain) ─────────────────────────────

/**
 * Send a message to the unified chat orchestrator.
 * This is the main conversational endpoint that coordinates all AI systems.
 *
 * @param {string} sessionId - Chat session ID (optional, creates new if not provided)
 * @param {string} message - User's message
 * @param {object} chartData - Optional chart data if not in session
 * @param {string} userSessionId - Optional existing user session to load chart from DB
 */
export const postChat = (sessionId, message, chartData = null, userSessionId = null) =>
  api.post('/api/chat', {
    session_id: sessionId,
    message,
    chart_data: chartData,
    user_session_id: userSessionId
  }, { timeout: 120000 }).then(r => r.data)

/**
 * Create a new chat session.
 * Optionally loads chart data from an existing user session.
 */
export const createChatSession = (userSessionId = null) =>
  api.post('/api/chat/session', { user_session_id: userSessionId }).then(r => r.data)

/**
 * Get chat session state including topics discussed, findings, etc.
 */
export const getChatSession = (sessionId) =>
  api.get(`/api/chat/session/${sessionId}`).then(r => r.data)

/**
 * Update chart data for a chat session.
 */
export const updateChatSessionChart = (sessionId, chartData) =>
  api.post(`/api/chat/session/${sessionId}/chart`, { chart_data: chartData }).then(r => r.data)

/**
 * Add a confirmed life event to the chat session.
 */
export const addChatSessionEvent = (sessionId, eventType, year, context = '') =>
  api.post(`/api/chat/session/${sessionId}/event`, {
    event_type: eventType,
    year,
    context
  }).then(r => r.data)

/**
 * Get proactive insights for a chat session.
 */
export const getChatInsights = (sessionId) =>
  api.get(`/api/chat/insights/${sessionId}`).then(r => r.data)

/**
 * Get intelligent follow-up suggestions for a chat session.
 */
export const getChatSuggestions = (sessionId) =>
  api.get(`/chat/suggestions/${sessionId}`).then(r => r.data)

/**
 * WebSocket URL for streaming chat responses.
 * Usage: new WebSocket(getChatWebSocketUrl())
 */
export const getChatWebSocketUrl = () => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = import.meta.env.DEV ? 'localhost:8000' : window.location.host
  return `${protocol}//${host}/ws/chat`
}

// ── Name Analysis API (Deep Sanskrit Phonetics + Learning) ─────────────────

/**
 * Get phonetic analysis of a name without chart data.
 * Returns both dominant-sound (Sanskrit conjunct) and classical interpretations.
 *
 * Example: "Praveen" returns:
 * - dominant: ra -> Libra (Pra has dominant R sound)
 * - classical: pa -> Virgo (P sound)
 */
export const getNamePhonetics = (name) =>
  api.get(`/names/phonetic/${encodeURIComponent(name)}`).then(r => r.data)

/**
 * Get the Vedic syllable for a name.
 * @param {boolean} useConjunctDominance - Use dominant sound from Sanskrit conjuncts (default: true)
 */
export const getNameSyllable = (name, useConjunctDominance = true) =>
  api.get(`/names/syllable/${encodeURIComponent(name)}`, {
    params: { use_conjunct_dominance: useConjunctDominance }
  }).then(r => r.data)

/**
 * Get nakshatra(s) and rashi(s) associated with a name.
 */
export const getNameNakshatra = (name, useConjunctDominance = true) =>
  api.get(`/names/nakshatra/${encodeURIComponent(name)}`, {
    params: { use_conjunct_dominance: useConjunctDominance }
  }).then(r => r.data)

/**
 * Perform deep analysis of a name against chart signifiers.
 * Checks house lords, karakas, aspects, combustion, etc.
 * @param {string} name - Name to analyze
 * @param {string} relation - native, father, mother, spouse, child, etc.
 * @param {object} chartData - Chart data with planets, lagna, houses
 */
export const analyzeNameDeep = (name, relation, chartData = null) =>
  api.post('/names/analyze', {
    name,
    relation,
    chart_data: chartData,
    use_conjunct_dominance: true
  }).then(r => r.data)

/**
 * Analyze multiple family member names against chart.
 * @param {object} familyNames - Dict of relation -> name
 * @param {object} chartData - Chart data
 */
export const analyzeFamilyNames = (familyNames, chartData) =>
  api.post('/names/analyze-family', {
    family_names: familyNames,
    chart_data: chartData
  }).then(r => r.data)

/**
 * Analyze name using both classical rules AND learned patterns.
 * The learning system improves over time based on user feedback.
 */
export const analyzeNameWithLearning = (name, relation, chartData) =>
  api.post('/names/analyze-with-learning', {
    name,
    relation,
    chart_data: chartData
  }).then(r => r.data)

/**
 * Record user feedback about name analysis accuracy.
 * This trains the learning system to improve future predictions.
 */
export const recordNameFeedback = (name, relation, confirmedMatch, chartData, indicatedRashi = null) =>
  api.post('/names/feedback', {
    name,
    relation,
    confirmed_match: confirmedMatch,
    indicated_rashi: indicatedRashi,
    interpretation_used: 'dominant',
    chart_data: chartData
  }).then(r => r.data)

/**
 * Get learning system statistics.
 */
export const getNameLearningStats = () =>
  api.get('/names/learning-stats').then(r => r.data)

/**
 * Get Sanskrit conjunct consonant mappings.
 * Explains why "Praveen" maps to Libra (Ra sound) instead of Virgo (Pa sound).
 */
export const getConjunctMappings = () =>
  api.get('/names/conjuncts').then(r => r.data)


// ── Confidence Tier API ────────────────────────────────────────────────────

/**
 * Get all confidence tiers with their criteria.
 * Returns the 5-tier system used to evaluate rule reliability.
 */
export const getConfidenceTiers = () =>
  api.get('/confidence/tiers').then(r => r.data)

/**
 * Get details for a specific confidence tier.
 * @param {number} tierNumber - 1-5
 */
export const getConfidenceTierDetails = (tierNumber) =>
  api.get(`/confidence/tier/${tierNumber}`).then(r => r.data)

/**
 * Calculate confidence score for a rule based on its source and validation.
 */
export const calculateRuleConfidence = (ruleText, sourceType, citation = null, validationCount = 0, successRate = 0.5) =>
  api.post('/confidence/calculate', {
    rule_text: ruleText,
    source_type: sourceType,
    citation,
    validation_count: validationCount,
    validation_success_rate: successRate
  }).then(r => r.data)

/**
 * Get information about modifying dasha lords (Mars, Rahu).
 * These affect timing/nature of events but don't block them.
 */
export const getModifyingLordsInfo = () =>
  api.get('/confidence/modifying-lords').then(r => r.data)

/**
 * Get dasha rules for a specific event type with confidence tiers.
 * @param {string} eventType - marriage, career, children, health, education, property
 */
export const getEventConfidenceRules = (eventType) =>
  api.get(`/confidence/event-rules/${eventType}`).then(r => r.data)


// ── Vedic Research Engine (5-Question Framework) ────────────────────────────
export const analyzeResearch = (data) => api.post('/api/research/analyze', data).then(r => r.data)
export const getResearchInsights = (sessionId) => api.get(`/api/research/insights/${sessionId}`).then(r => r.data)

// ── Birth Time Rectification (BTR) ──────────────────────────────────────────
export const getBTRProbes = (data) => api.post('/api/btr/probes', data).then(r => r.data)
export const runBTRSweep = (data) => api.post('/api/btr/sweep', data, { timeout: 120000 }).then(r => r.data)
export const runBTRRectify = (data) => api.post('/api/btr/rectify', data, { timeout: 120000 }).then(r => r.data)
export const getBTRFallback = (data) => api.post('/api/btr/fallback', data).then(r => r.data)
export const runBTRCoarseFineSweep = (data) => api.post('/api/btr/coarse-fine-sweep', data, { timeout: 180000 }).then(r => r.data)
export const analyzeFamilyConvergence = (data) => api.post('/api/research/family-convergence', data).then(r => r.data)

export { api }
