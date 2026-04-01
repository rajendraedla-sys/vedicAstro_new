import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { useStore } from '../store'
import {
  startNadiSession,
  verifyLagna,
  addNadiEvent,
  getNadiPredictions,
  getNadiSessionState,
  recalculateEvents
} from '../lib/api'
import FaceShapeDiagram from '../components/FaceShapeDiagram'
import BodyTypeDiagram from '../components/BodyTypeDiagram'
import NadiTrustMeter from '../components/NadiTrustMeter'
import {
  User, Eye, Ruler, Palette, Check, ChevronRight, ChevronLeft,
  Calendar, Sparkles, Brain, Target, Shield, ArrowRight, Loader2
} from 'lucide-react'

// Physical trait options for verification
const HEIGHT_OPTIONS = [
  { id: 'short', label: 'Below Average', description: '< 5\'4" / 163cm' },
  { id: 'medium', label: 'Average', description: '5\'4" - 5\'9" / 163-175cm' },
  { id: 'tall', label: 'Above Average', description: '> 5\'9" / 175cm' }
]

const COMPLEXION_OPTIONS = [
  { id: 'fair', label: 'Fair', color: '#fde8d7' },
  { id: 'medium', label: 'Medium', color: '#d4a574' },
  { id: 'olive', label: 'Olive', color: '#c4956a' },
  { id: 'dark', label: 'Dark', color: '#8b6914' }
]

const EYE_OPTIONS = [
  { id: 'large', label: 'Large & Expressive', icon: '👁️' },
  { id: 'medium', label: 'Medium / Normal', icon: '👀' },
  { id: 'small', label: 'Small / Deep-set', icon: '🔍' },
  { id: 'piercing', label: 'Piercing / Intense', icon: '⚡' }
]

const STEPS = ['face', 'body', 'height', 'features', 'events', 'predict']

// Helper to check localStorage directly for chart data
const checkLocalStorageForChart = () => {
  try {
    const stored = localStorage.getItem('jyotishai-store')
    if (stored) {
      const parsed = JSON.parse(stored)
      return parsed?.state?.hasChart && parsed?.state?.chartDigest
    }
  } catch (e) {
    return false
  }
  return false
}

export default function NadiSession() {
  const navigate = useNavigate()
  const { birthData, chartDigest, hasChart, setChart, setTrustScore, trustScore, sessionId: storeSessionId } = useStore()

  // Check localStorage directly to avoid hydration timing issues
  const hasChartInStorage = checkLocalStorageForChart()
  const chartExists = hasChart || hasChartInStorage

  // Start at physical verification if chart exists
  const [step, setStep] = useState(chartExists ? 1 : 0)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)

  // Session state - prioritize nadi session from localStorage, not regular session
  const [nadiSessionId, setNadiSessionId] = useState(() => {
    // Check for saved nadi session first
    const savedNadi = localStorage.getItem('nadiSessionId')
    if (savedNadi && savedNadi.startsWith('nadi_')) {
      return savedNadi
    }
    return null  // Don't fall back to storeSessionId - it's a different session type
  })
  const [sessionState, setSessionState] = useState(null)
  const [chartSummary, setChartSummary] = useState(null)
  const [verificationQuestions, setVerificationQuestions] = useState([])

  // Update chart summary when store hydrates
  useEffect(() => {
    if (chartDigest) {
      setChartSummary(chartDigest)
    } else if (hasChartInStorage) {
      // Try to get from localStorage directly
      try {
        const stored = localStorage.getItem('jyotishai-store')
        if (stored) {
          const parsed = JSON.parse(stored)
          if (parsed?.state?.chartDigest) {
            setChartSummary(parsed.state.chartDigest)
          }
        }
      } catch (e) {}
    }
  }, [chartDigest, hasChartInStorage])

  // Physical traits selections
  const [selectedFaceShape, setSelectedFaceShape] = useState(null)
  const [selectedBodyType, setSelectedBodyType] = useState(null)
  const [selectedHeight, setSelectedHeight] = useState(null)
  const [selectedComplexion, setSelectedComplexion] = useState(null)
  const [selectedEyes, setSelectedEyes] = useState(null)

  // Events
  const [events, setEvents] = useState([])
  const [confirmedEvents, setConfirmedEvents] = useState(0)
  const [newEventYear, setNewEventYear] = useState(2000)
  const [newEventType, setNewEventType] = useState('career_change')
  const [addingEvent, setAddingEvent] = useState(false)

  // Predictions
  const [predictions, setPredictions] = useState([])
  const [gateStatus, setGateStatus] = useState({ unlocked: false, reason: '' })

  // Family Analysis
  const [showFamilyForm, setShowFamilyForm] = useState(false)
  const [familyMember, setFamilyMember] = useState({ relation: 'father', name: '', dob: '' })

  // Birth form
  const [birthForm, setBirthForm] = useState({
    dob: birthData?.dob || '',
    tob: birthData?.tob || '',
    pob: birthData?.pob || 'Delhi',
    reliability_source: 'birth_certificate'
  })

  const currentLagna = chartSummary?.lagna || chartDigest?.lagna || 'Aries'

  // Redirect to birth entry if no chart exists
  useEffect(() => {
    if (!chartExists && step === 0) {
      // No chart computed - redirect to birth entry
      navigate('/birth')
    }
  }, [chartExists, navigate, step])

  // Auto-start nadi session when chart exists but no nadi session
  useEffect(() => {
    const autoStartNadiSession = async () => {
      // Only auto-start if:
      // 1. We have a chart (from store or localStorage)
      // 2. We don't have a nadi session yet
      // 3. We have birth data to use
      // 4. We're not currently loading
      if (chartExists && !nadiSessionId && birthData?.dob && birthData?.tob && birthData?.pob && !isLoading) {
        console.log('Auto-starting nadi session with birth data:', birthData.dob)
        setIsLoading(true)
        try {
          const result = await startNadiSession({
            dob: birthData.dob,
            tob: birthData.tob,
            pob: birthData.pob,
            reliability_source: birthForm.reliability_source || 'birth_certificate'
          })

          if (result.success) {
            setNadiSessionId(result.session_id)
            localStorage.setItem('nadiSessionId', result.session_id)
            setChartSummary(result.chart_summary)
            setVerificationQuestions(result.verification?.questions || [])
            console.log('Auto-started nadi session:', result.session_id)
          }
        } catch (err) {
          console.error('Failed to auto-start nadi session:', err)
        } finally {
          setIsLoading(false)
        }
      }
    }

    // Small delay to let loadExistingSession run first
    const timer = setTimeout(() => {
      autoStartNadiSession()
    }, 500)

    return () => clearTimeout(timer)
  }, [chartExists, nadiSessionId, birthData, isLoading])

  // Load existing session state if we have a session ID in URL or storage
  useEffect(() => {
    const loadExistingSession = async () => {
      const savedSessionId = localStorage.getItem('nadiSessionId')
      if (savedSessionId) {
        try {
          const state = await getNadiSessionState(savedSessionId)
          // Check if this is a valid session with proper state (not a newly created empty one)
          if (state && !state.error && state.chart_summary && state.current_state !== 'INIT') {
            setNadiSessionId(savedSessionId)
            setSessionState(state)
            setChartSummary(state.chart_summary)
            setTrustScore(state.trust_score || 0)
            setConfirmedEvents(state.events_confirmed || 0)
            const gateData = state.prediction_gate
            const isUnlocked = typeof gateData === 'object' ? gateData?.unlocked : !!gateData
            setGateStatus({
              unlocked: isUnlocked,
              unlock_path: gateData?.unlock_path,
              reason: gateData?.message || state.gate_status?.reason || ''
            })
            if (state.events && state.events.length > 0) {
              setEvents(state.events.map(e => ({
                id: e.id,
                type: e.event_type,
                year: e.year,
                dasha: e.dasha_period,
                matched: e.confidence > 0.5
              })))
            }
            if (state.lagna_confirmed) {
              setStep(5)
            } else if (state.chart_summary) {
              setStep(1)
            }
          } else {
            // Session is stale or invalid - clear it
            console.log('Session invalid or stale, clearing:', state?.current_state)
            localStorage.removeItem('nadiSessionId')
            setNadiSessionId(null)
          }
        } catch (err) {
          console.log('No existing session:', err)
          localStorage.removeItem('nadiSessionId')
          setNadiSessionId(null)
        }
      }
    }
    loadExistingSession()
  }, [])

  // Start Nadi session
  const handleStartSession = async () => {
    setIsLoading(true)
    setError(null)
    try {
      const result = await startNadiSession({
        dob: birthForm.dob,
        tob: birthForm.tob,
        pob: birthForm.pob,
        reliability_source: birthForm.reliability_source
      })

      if (result.success) {
        setNadiSessionId(result.session_id)
        localStorage.setItem('nadiSessionId', result.session_id)
        setChartSummary(result.chart_summary)
        setVerificationQuestions(result.verification?.questions || [])
        setTrustScore(0)
        setStep(1)

        if (result.knowledge_insights) {
          console.log('Knowledge Base Insights:', result.knowledge_insights)
        }
      } else {
        setError('Failed to start session')
      }
    } catch (err) {
      setError(err.message || 'Failed to start session')
    } finally {
      setIsLoading(false)
    }
  }

  // Submit Lagna verification
  const handleVerifyLagna = async () => {
    setIsLoading(true)
    setError(null)

    try {
      let sessionToUse = nadiSessionId

      // If no nadi session exists, create one first
      if (!sessionToUse && birthData?.dob && birthData?.tob && birthData?.pob) {
        console.log('Creating nadi session before verification...')
        const sessionResult = await startNadiSession({
          dob: birthData.dob,
          tob: birthData.tob,
          pob: birthData.pob,
          reliability_source: birthForm.reliability_source || 'birth_certificate'
        })

        if (sessionResult.success) {
          sessionToUse = sessionResult.session_id
          setNadiSessionId(sessionResult.session_id)
          localStorage.setItem('nadiSessionId', sessionResult.session_id)
          setChartSummary(sessionResult.chart_summary)
          console.log('Created nadi session:', sessionToUse)
        } else {
          throw new Error('Failed to create verification session')
        }
      }

      if (!sessionToUse) {
        setError('Please ensure your birth details are entered first')
        return
      }

      const responses = [
        { question_id: 'face_shape', answer: selectedFaceShape ? 'yes' : 'no' },
        { question_id: 'body_type', answer: selectedBodyType ? 'yes' : 'no' },
        { question_id: 'height', answer: selectedHeight ? 'yes' : 'no' },
        { question_id: 'complexion', answer: selectedComplexion ? 'yes' : 'partial' },
        { question_id: 'eyes', answer: selectedEyes ? 'yes' : 'partial' }
      ]

      const result = await verifyLagna(sessionToUse, responses)
      if (result.success) {
        setSessionState(prev => ({
          ...prev,
          lagna_confirmed: result.verified,
          trust_score: result.trust_score
        }))
        setTrustScore(result.trust_score)
        setStep(5)
      }
    } catch (err) {
      console.error('Lagna verification error:', err)
      setError(err.message || 'Verification failed. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  // Add timeline event
  const handleAddEvent = async () => {
    if (!nadiSessionId) return
    setAddingEvent(true)
    try {
      const result = await addNadiEvent(nadiSessionId, {
        event_type: newEventType,
        year: newEventYear,
        month: 6
      })

      if (result.success) {
        const isMatched = result.validation_result?.dasha_match ||
                          result.gochara_analysis?.matched ||
                          (result.validation_result?.confidence && result.validation_result.confidence > 0.5)
        setEvents(prev => [...prev, {
          id: result.event_id,
          type: newEventType,
          year: newEventYear,
          dasha: result.dasha_period || result.validation_result?.expected_dasha || 'Unknown',
          matched: isMatched,
          confidence: result.validation_result?.confidence || 0
        }])
        setSessionState(prev => ({
          ...prev,
          trust_score: result.trust_score,
          events_confirmed: result.events_confirmed,
          lagna_confirmed: prev?.lagna_confirmed
        }))
        setTrustScore(result.trust_score)
        setConfirmedEvents(result.events_confirmed || events.length + 1)
        const gateData = result.prediction_gate
        const isUnlocked = typeof gateData === 'object' ? gateData?.unlocked : !!gateData
        setGateStatus({
          unlocked: isUnlocked,
          unlock_path: gateData?.unlock_path,
          reason: gateData?.message || result.gate_status?.reason || '',
          debug: result.debug_info
        })

        console.log('Event added:', {
          dasha: result.dasha_period,
          validation: result.validation_result,
          gate: result.prediction_gate,
          events_confirmed: result.events_confirmed
        })
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setAddingEvent(false)
    }
  }

  // Get predictions
  const handleGetPredictions = async () => {
    if (!nadiSessionId) return
    setIsLoading(true)
    try {
      const result = await getNadiPredictions(nadiSessionId)
      if (result.success && result.predictions) {
        setPredictions(result.predictions)
        setStep(6)
      } else if (!result.unlocked) {
        setError(result.gate_status?.message || 'Predictions not yet available')
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setIsLoading(false)
    }
  }

  const reliabilityMultipliers = {
    hospital_record: 0.95,
    birth_certificate: 0.80,
    mothers_memory: 0.55,
    approximate: 0.20
  }

  const currentReliability = reliabilityMultipliers[birthForm.reliability_source] || 0.8

  return (
    <div className="min-h-screen bg-surface pt-14 pb-24 px-4 max-w-lg mx-auto">
      {/* Progress indicator - only show when step > 0 (chart exists) */}
      {step > 0 && (
        <div className="flex items-center justify-center gap-2 py-4">
          {STEPS.slice(0, -1).map((s, i) => {
            const stepNum = i + 1 // Steps are now 1-indexed visually
            const isComplete = step > stepNum
            const isCurrent = step === stepNum
            return (
              <div key={s} className="flex items-center">
                <motion.div
                  className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-label font-medium ${
                    isComplete ? 'bg-primary text-on-primary' :
                    isCurrent ? 'bg-primary-container text-on-primary-container ring-2 ring-primary' :
                    'bg-surface-container-high text-on-surface-variant'
                  }`}
                  animate={isCurrent ? { scale: [1, 1.1, 1] } : {}}
                  transition={{ duration: 1, repeat: isCurrent ? Infinity : 0 }}
                >
                  {isComplete ? <Check size={14} /> : stepNum}
                </motion.div>
                {i < STEPS.length - 2 && (
                  <div className={`w-8 h-0.5 ${isComplete ? 'bg-primary' : 'bg-surface-container-high'}`} />
                )}
              </div>
            )
          })}
        </div>
      )}

      <AnimatePresence mode="wait">
        {/* Step 0: No Chart - Redirect to Birth Entry */}
        {step === 0 && (
          <motion.div
            key="no-chart"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6 text-center"
          >
            <div className="py-12">
              <Shield className="w-16 h-16 text-primary mx-auto mb-4" />
              <h1 className="text-2xl font-headline font-bold text-on-surface">Chart Required</h1>
              <p className="text-on-surface-variant text-sm mt-2 font-body">
                Enter your birth details first to begin verification
              </p>
            </div>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => navigate('/birth')}
              className="w-full py-4 btn-primary font-semibold flex items-center justify-center gap-2"
            >
              <Sparkles size={20} />
              Enter Birth Details
            </motion.button>
          </motion.div>
        )}

        {/* Step 1: Face Shape Verification */}
        {step === 1 && (
          <motion.div
            key="face"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            <div className="text-center">
              <User className="w-10 h-10 text-primary mx-auto mb-2" />
              <h2 className="text-xl font-headline font-bold text-on-surface">Face Shape</h2>
              <p className="text-on-surface-variant text-sm mt-1 font-body">
                Your {currentLagna} Lagna suggests a specific face shape
              </p>
            </div>

            <FaceShapeDiagram
              lagna={currentLagna}
              selectedShape={selectedFaceShape}
              onSelect={setSelectedFaceShape}
              showComparison={true}
            />

            <div className="bg-surface-container-low rounded-xl shadow-card p-4">
              <p className="text-on-surface text-sm font-body">
                <span className="text-secondary font-label font-medium">Traditional Nadi texts</span> describe
                specific physical characteristics for each Lagna. Does your face shape match?
              </p>
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => navigate('/chart')}
                className="flex-1 py-3 rounded-xl border border-outline-variant/30 text-on-surface-variant font-body"
              >
                <ChevronLeft className="inline" size={16} /> Back to Chart
              </button>
              <button
                onClick={() => setStep(2)}
                disabled={!selectedFaceShape}
                className="flex-1 py-3 btn-primary font-medium disabled:opacity-50"
              >
                Continue <ChevronRight className="inline" size={16} />
              </button>
            </div>
          </motion.div>
        )}

        {/* Step 2: Body Type */}
        {step === 2 && (
          <motion.div
            key="body"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            <div className="text-center">
              <Ruler className="w-10 h-10 text-primary mx-auto mb-2" />
              <h2 className="text-xl font-headline font-bold text-on-surface">Body Type</h2>
              <p className="text-on-surface-variant text-sm mt-1 font-body">
                Select the build that best matches yours
              </p>
            </div>

            <BodyTypeDiagram
              lagna={currentLagna}
              selectedType={selectedBodyType}
              onSelect={setSelectedBodyType}
              showAll={true}
            />

            <div className="flex gap-3">
              <button
                onClick={() => setStep(1)}
                className="flex-1 py-3 rounded-xl border border-outline-variant/30 text-on-surface-variant font-body"
              >
                <ChevronLeft className="inline" size={16} /> Back
              </button>
              <button
                onClick={() => setStep(3)}
                disabled={!selectedBodyType}
                className="flex-1 py-3 btn-primary font-medium disabled:opacity-50"
              >
                Continue <ChevronRight className="inline" size={16} />
              </button>
            </div>
          </motion.div>
        )}

        {/* Step 3: Height */}
        {step === 3 && (
          <motion.div
            key="height"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            <div className="text-center">
              <Ruler className="w-10 h-10 text-primary mx-auto mb-2" />
              <h2 className="text-xl font-headline font-bold text-on-surface">Height & Stature</h2>
            </div>

            <div className="space-y-3">
              {HEIGHT_OPTIONS.map(opt => (
                <motion.button
                  key={opt.id}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => setSelectedHeight(opt.id)}
                  className={`w-full p-4 rounded-2xl border-2 text-left transition-all ${
                    selectedHeight === opt.id
                      ? 'border-primary bg-primary-container'
                      : 'border-outline-variant/30 hover:border-outline-variant'
                  }`}
                >
                  <p className={`font-label font-medium ${selectedHeight === opt.id ? 'text-on-primary-container' : 'text-on-surface'}`}>
                    {opt.label}
                  </p>
                  <p className="text-sm text-on-surface-variant font-body">{opt.description}</p>
                </motion.button>
              ))}
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setStep(2)}
                className="flex-1 py-3 rounded-xl border border-outline-variant/30 text-on-surface-variant font-body"
              >
                <ChevronLeft className="inline" size={16} /> Back
              </button>
              <button
                onClick={() => setStep(4)}
                disabled={!selectedHeight}
                className="flex-1 py-3 btn-primary font-medium disabled:opacity-50"
              >
                Continue <ChevronRight className="inline" size={16} />
              </button>
            </div>
          </motion.div>
        )}

        {/* Step 4: Complexion & Eyes */}
        {step === 4 && (
          <motion.div
            key="features"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            <div className="text-center">
              <Eye className="w-10 h-10 text-primary mx-auto mb-2" />
              <h2 className="text-xl font-headline font-bold text-on-surface">Complexion & Eyes</h2>
            </div>

            {/* Complexion */}
            <div>
              <p className="text-on-surface-variant text-sm mb-3 font-label">Skin Complexion</p>
              <div className="grid grid-cols-4 gap-2">
                {COMPLEXION_OPTIONS.map(opt => (
                  <motion.button
                    key={opt.id}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={() => setSelectedComplexion(opt.id)}
                    className={`p-3 rounded-xl border-2 transition-all ${
                      selectedComplexion === opt.id
                        ? 'border-primary'
                        : 'border-outline-variant/30'
                    }`}
                  >
                    <div
                      className="w-10 h-10 rounded-full mx-auto mb-2 ring-2 ring-white/20"
                      style={{ backgroundColor: opt.color }}
                    />
                    <p className="text-xs text-on-surface-variant font-label">{opt.label}</p>
                  </motion.button>
                ))}
              </div>
            </div>

            {/* Eyes */}
            <div>
              <p className="text-on-surface-variant text-sm mb-3 font-label">Eye Characteristics</p>
              <div className="grid grid-cols-2 gap-2">
                {EYE_OPTIONS.map(opt => (
                  <motion.button
                    key={opt.id}
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={() => setSelectedEyes(opt.id)}
                    className={`p-4 rounded-xl border-2 text-center transition-all ${
                      selectedEyes === opt.id
                        ? 'border-primary bg-primary-container'
                        : 'border-outline-variant/30'
                    }`}
                  >
                    <span className="text-2xl">{opt.icon}</span>
                    <p className={`text-sm mt-1 font-body ${selectedEyes === opt.id ? 'text-on-primary-container' : 'text-on-surface'}`}>{opt.label}</p>
                  </motion.button>
                ))}
              </div>
            </div>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={handleVerifyLagna}
              disabled={!selectedComplexion || !selectedEyes || isLoading}
              className="w-full py-4 btn-secondary font-bold flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {isLoading ? <Loader2 className="animate-spin" size={20} /> : <Shield size={20} />}
              Verify My Lagna
            </motion.button>

            <button
              onClick={() => setStep(3)}
              className="w-full py-3 rounded-xl border border-outline-variant/30 text-on-surface-variant font-body"
            >
              <ChevronLeft className="inline" size={16} /> Back
            </button>
          </motion.div>
        )}

        {/* Step 5: Events Verification */}
        {step === 5 && (
          <motion.div
            key="events"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            <div className="text-center">
              <Calendar className="w-10 h-10 text-primary mx-auto mb-2" />
              <h2 className="text-xl font-headline font-bold text-on-surface">Life Events</h2>
              <p className="text-on-surface-variant text-sm mt-1 font-body">
                Add significant events to verify your chart
              </p>
            </div>

            {/* Trust Meter */}
            <NadiTrustMeter
              score={sessionState?.trust_score || trustScore || 0}
              reliabilityMultiplier={currentReliability}
              lagnaConfirmed={sessionState?.lagna_confirmed}
              eventsConfirmed={confirmedEvents || events.length}
              gateOverride={gateStatus.unlocked}
            />

            {/* Added Events */}
            {events.length > 0 && (
              <div className="space-y-2">
                {events.map((ev, i) => (
                  <motion.div
                    key={ev.id}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="bg-surface-container-low rounded-xl shadow-card p-3 flex items-center justify-between"
                  >
                    <div>
                      <p className="text-on-surface text-sm font-body capitalize">
                        {ev.type.replace('_', ' ')} • {ev.year}
                      </p>
                      <p className="text-xs text-primary font-label">{ev.dasha}</p>
                    </div>
                    {ev.matched && (
                      <div className="w-6 h-6 rounded-full bg-tertiary-container flex items-center justify-center">
                        <Check className="w-4 h-4 text-on-tertiary-container" />
                      </div>
                    )}
                  </motion.div>
                ))}
              </div>
            )}

            {/* Add Event Form */}
            <div className="bg-surface-container-low rounded-xl shadow-card p-4 space-y-4">
              <p className="text-on-surface text-sm font-label font-medium">Add a life event</p>

              <select
                value={newEventType}
                onChange={(e) => setNewEventType(e.target.value)}
                className="w-full bg-surface-container border border-outline-variant/30 rounded-xl px-4 py-3 text-on-surface font-body focus:ring-2 focus:ring-primary focus:border-transparent"
              >
                <option value="career_change">Career Change</option>
                <option value="marriage">Marriage</option>
                <option value="child_birth">Child Born</option>
                <option value="relocation">Relocation</option>
                <option value="health">Health Episode</option>
                <option value="property">Property Purchase</option>
              </select>

              <div>
                <label className="text-on-surface-variant text-xs mb-1 block font-label">Year</label>
                <input
                  type="range"
                  min={1980}
                  max={2024}
                  value={newEventYear}
                  onChange={(e) => setNewEventYear(parseInt(e.target.value))}
                  className="w-full accent-primary"
                />
                <div className="flex justify-between text-xs text-on-surface-variant font-label">
                  <span>1980</span>
                  <span className="text-secondary font-medium">{newEventYear}</span>
                  <span>2024</span>
                </div>
              </div>

              <button
                onClick={handleAddEvent}
                disabled={addingEvent}
                className="w-full py-3 rounded-xl bg-surface-container-high hover:bg-surface-container-highest text-on-surface font-body font-medium flex items-center justify-center gap-2"
              >
                {addingEvent ? <Loader2 className="animate-spin" size={16} /> : null}
                Add Event
              </button>

              {/* Recalculate button if events exist */}
              {events.length > 0 && (
                <button
                  onClick={async () => {
                    if (!nadiSessionId) return
                    setAddingEvent(true)
                    try {
                      const result = await recalculateEvents(nadiSessionId)
                      if (result.success) {
                        const state = await getNadiSessionState(nadiSessionId)
                        if (state) {
                          setSessionState(state)
                          setTrustScore(state.trust_score || 0)
                          setGateStatus({ unlocked: state.prediction_gate })
                        }
                        setError(`Recalculated ${result.updated_count} events. Refresh to see updates.`)
                      }
                    } catch (err) {
                      setError(err.message)
                    } finally {
                      setAddingEvent(false)
                    }
                  }}
                  disabled={addingEvent}
                  className="w-full py-2 rounded-xl bg-primary-container hover:opacity-90 text-on-primary-container text-sm font-label font-medium flex items-center justify-center gap-2"
                >
                  Recalculate Dasha Periods
                </button>
              )}
            </div>

            {/* Family Analysis Section */}
            {events.length >= 2 && (
              <div className="bg-surface-container-low rounded-xl shadow-card p-4 space-y-3">
                <button
                  onClick={() => setShowFamilyForm(!showFamilyForm)}
                  className="w-full flex items-center justify-between text-sm"
                >
                  <span className="text-on-surface font-label font-medium">🔮 Family Verification (Optional)</span>
                  <ChevronRight className={`text-on-surface-variant transition-transform ${showFamilyForm ? 'rotate-90' : ''}`} size={16} />
                </button>

                {showFamilyForm && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    className="space-y-3 pt-3 border-t border-outline-variant/30"
                  >
                    <p className="text-xs text-on-surface-variant font-body">
                      Add family birth data to verify Nadi predictions through karaka matching
                    </p>

                    <select
                      value={familyMember.relation}
                      onChange={(e) => setFamilyMember(p => ({ ...p, relation: e.target.value }))}
                      className="w-full bg-surface-container border border-outline-variant/30 rounded-xl px-3 py-2 text-sm text-on-surface font-body"
                    >
                      <option value="father">Father</option>
                      <option value="mother">Mother</option>
                      <option value="spouse">Spouse</option>
                      <option value="child">Child</option>
                    </select>

                    <input
                      type="text"
                      value={familyMember.name}
                      onChange={(e) => setFamilyMember(p => ({ ...p, name: e.target.value }))}
                      placeholder="Name (for nakshatra matching)"
                      className="w-full bg-surface-container border border-outline-variant/30 rounded-xl px-3 py-2 text-sm text-on-surface font-body placeholder:text-on-surface-variant/50"
                    />

                    <input
                      type="date"
                      value={familyMember.dob}
                      onChange={(e) => setFamilyMember(p => ({ ...p, dob: e.target.value }))}
                      className="w-full bg-surface-container border border-outline-variant/30 rounded-xl px-3 py-2 text-sm text-on-surface font-body"
                    />

                    <button
                      onClick={async () => {
                        if (!nadiSessionId || !familyMember.dob) return
                        setAddingEvent(true)
                        try {
                          const resp = await fetch(`${import.meta.env.VITE_API_URL || ''}/api/family/add-chart`, {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                              session_id: nadiSessionId,
                              relation: familyMember.relation,
                              name: familyMember.name,
                              dob: familyMember.dob,
                              tob: '12:00',
                              pob: birthForm.pob
                            })
                          })
                          const result = await resp.json()
                          if (result.trust_boost) {
                            setTrustScore(result.trust_score)
                            setError(`✓ ${familyMember.relation} chart added! Trust +${Math.round(result.trust_boost)}`)
                          }
                          setFamilyMember({ relation: 'father', name: '', dob: '' })
                          setShowFamilyForm(false)
                        } catch (err) {
                          setError(err.message)
                        } finally {
                          setAddingEvent(false)
                        }
                      }}
                      disabled={!familyMember.dob || addingEvent}
                      className="w-full py-2 rounded-xl bg-primary-container hover:opacity-90 text-on-primary-container text-sm font-label font-medium disabled:opacity-50"
                    >
                      {addingEvent ? 'Adding...' : 'Add Family Chart'}
                    </button>
                  </motion.div>
                )}
              </div>
            )}

            {/* Get Predictions Button */}
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={handleGetPredictions}
              disabled={(!gateStatus.unlocked && events.length < 3) || isLoading}
              className={`w-full py-4 rounded-2xl font-bold flex items-center justify-center gap-2 ${
                gateStatus.unlocked || events.length >= 3
                  ? 'btn-secondary'
                  : 'bg-surface-container-high text-on-surface-variant'
              }`}
            >
              {isLoading ? <Loader2 className="animate-spin" size={20} /> : <Brain size={20} />}
              {gateStatus.unlocked
                ? 'Get Predictions'
                : events.length >= 3
                  ? 'Unlock Predictions'
                  : `Add ${3 - events.length} more events`}
            </motion.button>

            {/* Gate status info */}
            {!gateStatus.unlocked && events.length >= 3 && (
              <div className="text-center text-sm text-on-surface-variant mt-2 font-body">
                <p>Gate Status: Trust {Math.round(trustScore)}/65, Events: {confirmedEvents}/3</p>
                {gateStatus.reason && <p className="text-xs text-secondary font-label">{gateStatus.reason}</p>}
              </div>
            )}
          </motion.div>
        )}

        {/* Step 6: Predictions */}
        {step === 6 && predictions.length > 0 && (
          <motion.div
            key="predict"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            <div className="text-center">
              <motion.div
                animate={{ rotate: [0, 10, -10, 0] }}
                transition={{ duration: 2, repeat: Infinity }}
              >
                <Sparkles className="w-12 h-12 text-secondary mx-auto mb-2" />
              </motion.div>
              <h2 className="text-2xl font-headline font-bold text-on-surface">Your Predictions</h2>
              <p className="text-on-surface-variant text-sm mt-1 font-body">
                Based on verified chart analysis
              </p>
            </div>

            <div className="space-y-4">
              {predictions.map((pred, i) => (
                <motion.div
                  key={pred.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.2 }}
                  className="bg-surface-container-low rounded-xl shadow-card p-5"
                >
                  <div className="flex items-start justify-between mb-3">
                    <div>
                      <p className="text-primary text-xs font-label font-semibold uppercase">
                        {pred.topic}
                      </p>
                      <p className="text-on-surface font-body font-medium mt-1">{pred.summary}</p>
                    </div>
                    <div className="text-right">
                      <p className="text-secondary text-2xl font-headline font-bold">
                        {Math.round(pred.actual_confidence * 100)}%
                      </p>
                      <p className="text-xs text-on-surface-variant font-label">confidence</p>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 text-xs text-on-surface-variant font-label">
                    <Target size={12} />
                    <span>Timing: {
                      typeof pred.timing === 'object'
                        ? `${pred.timing.start || ''} - ${pred.timing.end || ''}`
                        : (pred.timing || 'Not specified')
                    }</span>
                  </div>

                  <div className="mt-3 pt-3 border-t border-outline-variant/30">
                    <p className="text-xs text-on-surface-variant mb-2 font-label">Based on:</p>
                    <div className="flex flex-wrap gap-1">
                      {pred.factors?.map((factor, j) => (
                        <span key={j} className="px-2 py-1 bg-surface-container rounded-lg text-xs text-on-surface-variant font-label">
                          {factor}
                        </span>
                      ))}
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>

            <button
              onClick={() => navigate('/oracle')}
              className="w-full py-4 btn-primary font-semibold flex items-center justify-center gap-2"
            >
              Continue to Oracle <ArrowRight size={18} />
            </button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Error display */}
      {error && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="fixed bottom-20 left-4 right-4 p-4 bg-error-container border border-error/30 rounded-xl text-on-error-container text-sm font-body"
        >
          {error}
          <button onClick={() => setError(null)} className="ml-2 text-error">×</button>
        </motion.div>
      )}
    </div>
  )
}
