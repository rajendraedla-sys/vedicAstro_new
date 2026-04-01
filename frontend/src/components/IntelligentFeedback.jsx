import { useState, useEffect } from 'react'
import { useStore } from '../store'
import { QuickEventProbe, AIObservationStack } from './AIObservationProbe'

const API_BASE = ''

// Lagna verification component with physical traits
export function LagnaVerification({ lagna, sessionId: propSessionId, onComplete }) {
  const [traits, setTraits] = useState(null)
  const [responses, setResponses] = useState({})
  const [loading, setLoading] = useState(true)
  const [submitted, setSubmitted] = useState(false)

  useEffect(() => {
    if (lagna) {
      fetch(`${API_BASE}/api/intelligent-feedback/lagna-traits/${lagna}`)
        .then(r => r.json())
        .then(data => {
          setTraits(data)
          setLoading(false)
        })
        .catch(() => setLoading(false))
    }
  }, [lagna])

  const handleResponse = (traitId, value) => {
    setResponses(prev => ({ ...prev, [traitId]: value }))
  }

  const handleSubmit = async () => {
    const sessionId = propSessionId || useStore.getState().sessionId
    let totalTrust = 0
    let matches = 0
    let total = 0

    for (const [traitId, response] of Object.entries(responses)) {
      const expected = traits?.traits?.[traitId]
      total++
      try {
        const res = await fetch(`${API_BASE}/api/intelligent-feedback/response`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            session_id: sessionId,
            probe_id: `lagna_${traitId}`,
            response: response,
            expected: expected
          })
        })
        const data = await res.json()
        totalTrust += data.trust_adjustment || 0
        if (response === expected || response === 'yes' ||
            (expected && response && expected.toLowerCase() === response.toLowerCase())) {
          matches++
        } else if (response === 'partial' || response === 'partially') {
          matches += 0.5
        }
      } catch (e) {
        console.error('Failed to submit feedback:', e)
      }
    }

    setSubmitted(true)
    const matchRatio = total > 0 ? matches / total : 0
    const matchLevel = matchRatio >= 0.75 ? 'full' : matchRatio >= 0.4 ? 'partial' : 'minimal'
    if (onComplete) onComplete({ totalTrust, matchLevel, matchRatio })
  }

  if (loading) {
    return (
      <div className="bg-surface-container rounded-lg p-4 animate-pulse">
        <div className="h-6 bg-surface-container-high rounded w-1/3 mb-4" />
        <div className="space-y-3">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-12 bg-surface-container-high rounded" />
          ))}
        </div>
      </div>
    )
  }

  if (!traits) return null

  if (submitted) {
    return (
      <div className="bg-tertiary-container/30 border border-tertiary/30 rounded-lg p-4">
        <div className="flex items-center gap-2 text-tertiary">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
          <span className="font-label font-medium">Lagna Verification Complete</span>
        </div>
        <p className="text-on-surface-variant text-sm mt-2 font-body">
          Your physical traits have been matched against {lagna} Lagna characteristics.
        </p>
      </div>
    )
  }

  return (
    <div className="bg-surface-container border border-outline-variant/30 rounded-lg p-4">
      <h3 className="text-lg font-headline font-semibold text-secondary mb-3">
        Lagna Verification: {lagna}
      </h3>
      <p className="text-on-surface-variant text-sm mb-4 font-body">
        Based on your {lagna} Lagna, we expect certain physical characteristics.
        Please confirm which traits match your appearance.
      </p>

      <div className="space-y-4">
        {/* Face Shape */}
        <div className="bg-surface-container-low rounded-lg p-3">
          <label className="text-on-surface text-sm font-label font-medium mb-2 block">
            Face Shape: <span className="text-secondary">{traits.traits.face_shape}</span> expected
          </label>
          <p className="text-on-surface-variant text-xs mb-2 font-body">{traits.traits.face}</p>
          <div className="flex flex-wrap gap-2">
            {['oval', 'round', 'square', 'long', 'angular', 'heart'].map(shape => (
              <button
                key={shape}
                onClick={() => handleResponse('face_shape', shape)}
                className={`px-3 py-1.5 rounded text-sm font-label transition-colors ${
                  responses.face_shape === shape
                    ? 'bg-secondary text-on-secondary'
                    : 'bg-surface-container-high text-on-surface hover:bg-surface-container-highest'
                }`}
              >
                {shape}
              </button>
            ))}
          </div>
        </div>

        {/* Body Type */}
        <div className="bg-surface-container-low rounded-lg p-3">
          <label className="text-on-surface text-sm font-label font-medium mb-2 block">
            Body Type: <span className="text-secondary">{traits.traits.body_type}</span> expected
          </label>
          <p className="text-on-surface-variant text-xs mb-2 font-body">{traits.traits.build}</p>
          <div className="flex flex-wrap gap-2">
            {['athletic', 'slim', 'stocky', 'soft', 'lean', 'compact', 'balanced'].map(type => (
              <button
                key={type}
                onClick={() => handleResponse('body_type', type)}
                className={`px-3 py-1.5 rounded text-sm font-label transition-colors ${
                  responses.body_type === type
                    ? 'bg-secondary text-on-secondary'
                    : 'bg-surface-container-high text-on-surface hover:bg-surface-container-highest'
                }`}
              >
                {type}
              </button>
            ))}
          </div>
        </div>

        {/* Height */}
        <div className="bg-surface-container-low rounded-lg p-3">
          <label className="text-on-surface text-sm font-label font-medium mb-2 block">
            Height matches: <span className="text-secondary">{traits.traits.height}</span>?
          </label>
          <div className="flex gap-2">
            {['yes', 'partial', 'no'].map(answer => (
              <button
                key={answer}
                onClick={() => handleResponse('height', answer)}
                className={`px-4 py-1.5 rounded text-sm font-label transition-colors ${
                  responses.height === answer
                    ? answer === 'yes' ? 'bg-tertiary text-on-tertiary' :
                      answer === 'partial' ? 'bg-secondary text-on-secondary' :
                      'bg-error text-on-error'
                    : 'bg-surface-container-high text-on-surface hover:bg-surface-container-highest'
                }`}
              >
                {answer === 'yes' ? 'Yes' : answer === 'partial' ? 'Partially' : 'No'}
              </button>
            ))}
          </div>
        </div>

        {/* Distinguishing Feature */}
        <div className="bg-surface-container-low rounded-lg p-3">
          <label className="text-on-surface text-sm font-label font-medium mb-2 block">
            Do you have: <span className="text-secondary">{traits.traits.distinguishing}</span>?
          </label>
          <div className="flex gap-2">
            {['yes', 'partial', 'no'].map(answer => (
              <button
                key={answer}
                onClick={() => handleResponse('distinguishing', answer)}
                className={`px-4 py-1.5 rounded text-sm font-label transition-colors ${
                  responses.distinguishing === answer
                    ? answer === 'yes' ? 'bg-tertiary text-on-tertiary' :
                      answer === 'partial' ? 'bg-secondary text-on-secondary' :
                      'bg-error text-on-error'
                    : 'bg-surface-container-high text-on-surface hover:bg-surface-container-highest'
                }`}
              >
                {answer === 'yes' ? 'Yes' : answer === 'partial' ? 'Somewhat' : 'No'}
              </button>
            ))}
          </div>
        </div>
      </div>

      <button
        onClick={handleSubmit}
        disabled={Object.keys(responses).length < 2}
        className="mt-4 w-full py-2 btn-secondary disabled:bg-surface-container-high disabled:text-on-surface-variant disabled:cursor-not-allowed font-medium rounded-lg transition-colors"
      >
        Submit Verification
      </button>
    </div>
  )
}


// Age-based event probes
export function AgeBasedProbes({ sessionId, onProbeAnswer }) {
  const [probes, setProbes] = useState([])
  const [loading, setLoading] = useState(true)
  const [answers, setAnswers] = useState({})
  const [currentAge, setCurrentAge] = useState(0)

  useEffect(() => {
    if (sessionId) {
      fetch(`${API_BASE}/api/intelligent-feedback/age-probes/${sessionId}?limit=8`)
        .then(r => r.json())
        .then(data => {
          setProbes(data.probes || [])
          setCurrentAge(data.current_age || 0)
          setLoading(false)
        })
        .catch(() => setLoading(false))
    }
  }, [sessionId])

  const handleAnswer = async (probeId, answer) => {
    setAnswers(prev => ({ ...prev, [probeId]: answer }))

    try {
      const res = await fetch(`${API_BASE}/api/intelligent-feedback/response`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          probe_id: probeId,
          response: answer
        })
      })
      const data = await res.json()
      if (onProbeAnswer) onProbeAnswer(data)
    } catch (e) {
      console.error('Failed to submit probe answer:', e)
    }
  }

  if (loading) {
    return (
      <div className="animate-pulse space-y-3">
        {[1, 2, 3].map(i => (
          <div key={i} className="h-20 bg-surface-container-high rounded-lg" />
        ))}
      </div>
    )
  }

  if (probes.length === 0) return null

  return (
    <div className="space-y-3">
      <h3 className="text-lg font-headline font-semibold text-primary flex items-center gap-2">
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
        </svg>
        Life Events (Age {currentAge})
      </h3>
      <p className="text-on-surface-variant text-sm font-body">
        Based on your age, please confirm these life events to improve prediction accuracy.
      </p>

      {probes.map(probe => (
        <div
          key={probe.id}
          className={`bg-surface-container border rounded-lg p-3 transition-colors ${
            answers[probe.id] ? 'border-tertiary/30' : 'border-outline-variant/30'
          }`}
        >
          <p className="text-on-surface text-sm mb-2 font-body">{probe.question}</p>
          {probe.year_range && (
            <p className="text-on-surface-variant text-xs mb-2 font-label">
              Period: {probe.year_range[0]} - {probe.year_range[1]}
            </p>
          )}
          <div className="flex gap-2">
            {['yes', 'no', 'partially'].map(answer => (
              <button
                key={answer}
                onClick={() => handleAnswer(probe.id, answer)}
                className={`px-3 py-1 rounded text-xs font-label transition-colors ${
                  answers[probe.id] === answer
                    ? answer === 'yes' ? 'bg-tertiary text-on-tertiary' :
                      answer === 'partially' ? 'bg-secondary text-on-secondary' :
                      'bg-surface-container-highest text-on-surface'
                    : 'bg-surface-container-high text-on-surface-variant hover:bg-surface-container-highest'
                }`}
              >
                {answer === 'yes' ? 'Yes' : answer === 'no' ? 'No' : 'Partially'}
              </button>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}


// Dasha-based event probes
export function DashaBasedProbes({ sessionId, onProbeAnswer }) {
  const [probes, setProbes] = useState([])
  const [loading, setLoading] = useState(true)
  const [answers, setAnswers] = useState({})

  useEffect(() => {
    if (sessionId) {
      fetch(`${API_BASE}/api/intelligent-feedback/dasha-probes/${sessionId}?limit=6`)
        .then(r => r.json())
        .then(data => {
          setProbes(data.probes || [])
          setLoading(false)
        })
        .catch(() => setLoading(false))
    }
  }, [sessionId])

  const handleAnswer = async (probeId, answer, dashaInfo) => {
    setAnswers(prev => ({ ...prev, [probeId]: answer }))

    try {
      const res = await fetch(`${API_BASE}/api/intelligent-feedback/response`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          probe_id: probeId,
          response: answer
        })
      })
      const data = await res.json()
      if (onProbeAnswer) onProbeAnswer(data)
    } catch (e) {
      console.error('Failed to submit probe answer:', e)
    }
  }

  if (loading) {
    return (
      <div className="animate-pulse space-y-3">
        {[1, 2].map(i => (
          <div key={i} className="h-20 bg-surface-container-high rounded-lg" />
        ))}
      </div>
    )
  }

  if (probes.length === 0) return null

  return (
    <div className="space-y-3">
      <h3 className="text-lg font-headline font-semibold text-primary flex items-center gap-2">
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
        </svg>
        Dasha Period Events
      </h3>
      <p className="text-on-surface-variant text-sm font-body">
        These questions are based on your planetary dasha periods. Accurate answers greatly improve predictions.
      </p>

      {probes.map(probe => (
        <div
          key={probe.id}
          className={`bg-surface-container border rounded-lg p-3 transition-colors ${
            answers[probe.id] ? 'border-primary/30' : 'border-outline-variant/30'
          }`}
        >
          <div className="flex items-center gap-2 mb-1">
            <span className="text-xs px-2 py-0.5 bg-primary-container text-on-primary-container rounded font-label">
              {probe.dasha_period}
            </span>
            {probe.year_range && (
              <span className="text-xs text-on-surface-variant font-label">
                ~{probe.year_range[0]}
              </span>
            )}
          </div>
          <p className="text-on-surface text-sm mb-2 font-body">{probe.question}</p>
          <div className="flex gap-2">
            {['yes', 'no', 'dont_remember'].map(answer => (
              <button
                key={answer}
                onClick={() => handleAnswer(probe.id, answer, probe.dasha_period)}
                className={`px-3 py-1 rounded text-xs font-label transition-colors ${
                  answers[probe.id] === answer
                    ? answer === 'yes' ? 'bg-tertiary text-on-tertiary' :
                      answer === 'dont_remember' ? 'bg-surface-container-highest text-on-surface' :
                      'bg-surface-container-highest text-on-surface'
                    : 'bg-surface-container-high text-on-surface-variant hover:bg-surface-container-highest'
                }`}
              >
                {answer === 'yes' ? 'Yes' : answer === 'no' ? 'No' : "Don't Remember"}
              </button>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}


// Human-readable prediction card
export function PredictionCard({ prediction }) {
  const [expanded, setExpanded] = useState(false)

  const outlookColors = {
    favorable: 'border-tertiary/30 bg-tertiary-container/20',
    challenging: 'border-error/30 bg-error-container/20',
    mixed: 'border-secondary/30 bg-secondary-container/20'
  }

  const outlookIcons = {
    favorable: (
      <svg className="w-5 h-5 text-tertiary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    ),
    challenging: (
      <svg className="w-5 h-5 text-error" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
      </svg>
    ),
    mixed: (
      <svg className="w-5 h-5 text-secondary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    )
  }

  return (
    <div className={`border rounded-lg p-4 ${outlookColors[prediction.outlook] || outlookColors.mixed}`}>
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          {outlookIcons[prediction.outlook]}
          <h4 className="font-headline font-semibold text-on-surface capitalize">{prediction.topic}</h4>
        </div>
        <div className="flex items-center gap-2">
          <span className={`text-sm font-label font-medium ${
            prediction.confidence >= 70 ? 'text-tertiary' :
            prediction.confidence >= 50 ? 'text-secondary' : 'text-on-surface-variant'
          }`}>
            {prediction.confidence}% confident
          </span>
        </div>
      </div>

      {/* Period */}
      <div className="text-xs text-on-surface-variant mb-2 font-label">
        Period: {prediction.period}
      </div>

      {/* Specific Predictions */}
      {prediction.specific_predictions?.length > 0 && (
        <div className="mb-3">
          {prediction.specific_predictions.map((pred, i) => (
            <p key={i} className="text-on-surface text-sm font-body">
              {pred}
            </p>
          ))}
        </div>
      )}

      {/* Expand/Collapse */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="text-sm text-primary hover:text-primary/80 font-label flex items-center gap-1"
      >
        {expanded ? 'Hide details' : 'Show why'}
        <svg
          className={`w-4 h-4 transition-transform ${expanded ? 'rotate-180' : ''}`}
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {expanded && (
        <div className="mt-3 space-y-3 border-t border-outline-variant/30 pt-3">
          {/* Why Favorable */}
          {prediction.why_favorable?.length > 0 && (
            <div>
              <h5 className="text-xs font-label font-medium text-tertiary mb-1">Favorable Factors:</h5>
              <ul className="text-xs text-on-surface-variant space-y-1 font-body">
                {prediction.why_favorable.map((factor, i) => (
                  <li key={i} className="flex items-start gap-1">
                    <span className="text-tertiary">+</span>
                    {factor}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Why Challenging */}
          {prediction.why_challenging?.length > 0 && (
            <div>
              <h5 className="text-xs font-label font-medium text-error mb-1">Challenging Factors:</h5>
              <ul className="text-xs text-on-surface-variant space-y-1 font-body">
                {prediction.why_challenging.map((factor, i) => (
                  <li key={i} className="flex items-start gap-1">
                    <span className="text-error">-</span>
                    {factor}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Timing Factors */}
          {prediction.timing_factors?.length > 0 && (
            <div>
              <h5 className="text-xs font-label font-medium text-primary mb-1">Timing:</h5>
              <ul className="text-xs text-on-surface-variant space-y-1 font-body">
                {prediction.timing_factors.map((factor, i) => (
                  <li key={i}>{factor}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Cautions */}
          {prediction.cautions?.length > 0 && (
            <div className="bg-secondary-container/20 border border-secondary/20 rounded p-2">
              <h5 className="text-xs font-label font-medium text-secondary mb-1">Cautions:</h5>
              <ul className="text-xs text-on-surface-variant space-y-1 font-body">
                {prediction.cautions.map((caution, i) => (
                  <li key={i}>{caution}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Similar Charts Note */}
          {prediction.similar_charts_note && (
            <p className="text-xs text-on-surface-variant italic font-body">
              {prediction.similar_charts_note}
            </p>
          )}

          {/* Confidence Breakdown */}
          {prediction.confidence_breakdown && (
            <div>
              <h5 className="text-xs font-label font-medium text-on-surface-variant mb-1">Confidence Breakdown:</h5>
              <div className="flex flex-wrap gap-2">
                {Object.entries(prediction.confidence_breakdown).map(([key, value]) => (
                  <span key={key} className="text-xs px-2 py-0.5 bg-surface-container rounded font-label">
                    {key.replace('_', ' ')}: +{value}%
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}


// Main Intelligent Feedback Panel
export function IntelligentFeedbackPanel({ sessionId, chartDigest, onTrustUpdate }) {
  const [predictions, setPredictions] = useState([])
  const [loadingPredictions, setLoadingPredictions] = useState(false)
  const [activeTab, setActiveTab] = useState('verification')
  const [trustDelta, setTrustDelta] = useState(0)
  const [aiObservations, setAiObservations] = useState([])

  const lagna = chartDigest?.lagna || 'Aries'

  useEffect(() => {
    if (chartDigest && aiObservations.length === 0) {
      const observations = []

      if (chartDigest.sun_sign) {
        observations.push({
          id: 'sun_sign',
          text: `Your Sun is in ${chartDigest.sun_sign}. This suggests a ${chartDigest.sun_sign === 'Leo' ? 'confident and creative' : chartDigest.sun_sign === 'Cancer' ? 'nurturing and protective' : 'strong'} core personality.`,
          context: 'Sun Position'
        })
      }

      if (chartDigest.moon_sign) {
        observations.push({
          id: 'moon_sign',
          text: `Your Moon is in ${chartDigest.moon_sign}, indicating ${chartDigest.moon_sign === 'Scorpio' ? 'intense emotions and deep intuition' : chartDigest.moon_sign === 'Taurus' ? 'emotional stability and comfort-seeking' : 'emotional depth'}.`,
          context: 'Moon Position'
        })
      }

      if (chartDigest.active_dasha?.maha_dasha) {
        observations.push({
          id: 'current_dasha',
          text: `You are currently running ${chartDigest.active_dasha.maha_dasha} Mahadasha. This period emphasizes ${chartDigest.active_dasha.maha_dasha === 'Saturn' ? 'discipline, hard work, and karmic lessons' : chartDigest.active_dasha.maha_dasha === 'Jupiter' ? 'growth, wisdom, and good fortune' : 'the qualities of this planet'}.`,
          context: 'Current Dasha'
        })
      }

      setAiObservations(observations)
    }
  }, [chartDigest])

  const handleProbeAnswer = (data) => {
    setTrustDelta(prev => prev + (data.trust_adjustment || 0))
    if (onTrustUpdate) onTrustUpdate(data.total_trust_score)
  }

  const handleLagnaComplete = (result) => {
    const delta = result?.totalTrust || result || 0
    setTrustDelta(prev => prev + delta)
    if (onTrustUpdate && result?.totalTrust) {
      onTrustUpdate(useStore.getState().trustScore + delta)
    }
    setActiveTab('age_events')
  }

  const loadPredictions = async () => {
    setLoadingPredictions(true)
    try {
      const res = await fetch(`${API_BASE}/api/intelligent-feedback/predictions/${sessionId}?topic=all`)
      const data = await res.json()
      setPredictions(data.predictions || [])
    } catch (e) {
      console.error('Failed to load predictions:', e)
    } finally {
      setLoadingPredictions(false)
    }
  }

  useEffect(() => {
    if (activeTab === 'predictions' && predictions.length === 0) {
      loadPredictions()
    }
  }, [activeTab])

  const handleObservationRespond = async (observationId, response) => {
    try {
      const res = await fetch(`${API_BASE}/api/intelligent-feedback/response`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          probe_id: `observation_${observationId}`,
          response: response
        })
      })
      const data = await res.json()
      setTrustDelta(prev => prev + (data.trust_adjustment || 0))
      if (onTrustUpdate && data.total_trust_score) {
        onTrustUpdate(data.total_trust_score)
      }
    } catch (e) {
      console.error('Failed to submit observation response:', e)
    }
  }

  const tabs = [
    { id: 'verification', label: 'Verify Lagna', icon: '1' },
    { id: 'observations', label: 'AI Insights', icon: '2' },
    { id: 'age_events', label: 'Life Events', icon: '3' },
    { id: 'dasha_events', label: 'Dasha', icon: '4' },
    { id: 'predictions', label: 'Predict', icon: '5' }
  ]

  return (
    <div className="bg-surface-container-low border border-outline-variant/30 rounded-xl overflow-hidden shadow-card">
      {/* Header */}
      <div className="bg-gradient-to-r from-secondary-container/30 to-primary-container/30 px-4 py-3 border-b border-outline-variant/30">
        <div className="flex items-center justify-between">
          <h2 className="font-headline font-semibold text-on-surface">Intelligent Feedback</h2>
          {trustDelta > 0 && (
            <span className="text-xs px-2 py-1 bg-tertiary-container text-on-tertiary-container rounded font-label">
              +{trustDelta} trust gained
            </span>
          )}
        </div>
        <p className="text-xs text-on-surface-variant mt-1 font-body">
          Complete these steps to unlock accurate, personalized predictions
        </p>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-outline-variant/30">
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 px-3 py-2 text-sm font-label font-medium transition-colors ${
              activeTab === tab.id
                ? 'bg-surface-container text-on-surface border-b-2 border-secondary'
                : 'text-on-surface-variant hover:text-on-surface hover:bg-surface-container/50'
            }`}
          >
            <span className="inline-flex items-center gap-1">
              <span className={`w-5 h-5 rounded-full text-xs flex items-center justify-center ${
                activeTab === tab.id ? 'bg-secondary text-on-secondary' : 'bg-surface-container-high'
              }`}>
                {tab.icon}
              </span>
              <span className="hidden sm:inline">{tab.label}</span>
            </span>
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="p-4">
        {activeTab === 'verification' && (
          <LagnaVerification lagna={lagna} sessionId={sessionId} onComplete={handleLagnaComplete} />
        )}

        {activeTab === 'observations' && (
          <div className="space-y-4">
            <h3 className="text-lg font-headline font-semibold text-primary flex items-center gap-2">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
              AI Chart Observations
            </h3>
            <p className="text-on-surface-variant text-sm font-body">
              Review these AI-generated observations about your chart. Your confirmations help calibrate predictions.
            </p>
            {aiObservations.length > 0 ? (
              <AIObservationStack
                observations={aiObservations}
                onRespond={handleObservationRespond}
                maxVisible={1}
              />
            ) : (
              <div className="text-center py-8 text-on-surface-variant">
                <p className="font-body">No observations available yet.</p>
                <p className="text-sm mt-2 font-body">Complete the Lagna verification first.</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'age_events' && (
          <AgeBasedProbes sessionId={sessionId} onProbeAnswer={handleProbeAnswer} />
        )}

        {activeTab === 'dasha_events' && (
          <DashaBasedProbes sessionId={sessionId} onProbeAnswer={handleProbeAnswer} />
        )}

        {activeTab === 'predictions' && (
          <div className="space-y-4">
            {loadingPredictions ? (
              <div className="animate-pulse space-y-3">
                {[1, 2, 3].map(i => (
                  <div key={i} className="h-32 bg-surface-container-high rounded-lg" />
                ))}
              </div>
            ) : predictions.length > 0 ? (
              predictions.map((pred, i) => (
                <PredictionCard key={i} prediction={pred} />
              ))
            ) : (
              <div className="text-center py-8 text-on-surface-variant">
                <p className="font-body">Complete verification steps to unlock predictions</p>
                <button
                  onClick={loadPredictions}
                  className="mt-3 px-4 py-2 btn-secondary text-sm"
                >
                  Load Predictions Anyway
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default IntelligentFeedbackPanel
