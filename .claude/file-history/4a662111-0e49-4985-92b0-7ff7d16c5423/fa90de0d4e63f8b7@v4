import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useStore } from '../store'
import { getBTRProbes, runBTRRectify, api } from '../lib/api'
import { Loader2, CheckCircle, AlertTriangle, Clock, ChevronRight, RotateCcw, MessageCircle } from 'lucide-react'

const STEP_LABELS = {
  intro: 'Welcome',
  probing: 'Life Questions',
  computing: 'Synchronizing...',
  result: 'Rectified',
}

export default function BTRChatInterface({ onComplete, onSkip }) {
  const { birthData, chartDigest, sessionId, setChart, applyRectification, setBTRResult } = useStore()
  const [step, setStep] = useState('intro')
  const [probes, setProbes] = useState([])
  const [ageGroup, setAgeGroup] = useState('')
  const [currentProbe, setCurrentProbe] = useState(0)
  const [answers, setAnswers] = useState([])
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)
  const chatEndRef = useRef(null)

  // Auto-scroll to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [currentProbe, step, answers])

  const handleStart = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getBTRProbes({
        dob: birthData?.dob,
        chart_data: chartDigest,
      })
      setProbes(data.probes || [])
      setAgeGroup(data.age_group || '')
      setStep('probing')
    } catch (e) {
      setError('Failed to load questions: ' + (e?.response?.data?.detail || e.message))
    } finally {
      setLoading(false)
    }
  }

  const handleAnswer = (probe, answer) => {
    const newAnswer = {
      event_type: probe.event_type,
      varga: probe.varga,
      user_answer: answer,
      weight: probe.weight,
    }
    const updated = [...answers, newAnswer]
    setAnswers(updated)

    if (currentProbe < probes.length - 1) {
      setCurrentProbe(currentProbe + 1)
    } else {
      // All probes answered — run rectification
      handleRectify(updated)
    }
  }

  const handleSkipProbe = async () => {
    // Adaptive probing: try to get a fallback question before skipping
    const currentId = probes[currentProbe]?.id
    if (currentId) {
      try {
        const fb = await api.post('/api/btr/fallback', {
          skipped_probe_id: currentId,
          dob: birthData?.dob,
        }).then(r => r.data)
        if (fb.probe) {
          // Replace current probe with fallback
          const newProbes = [...probes]
          newProbes[currentProbe] = fb.probe
          setProbes(newProbes)
          return  // Don't advance — show fallback question
        }
      } catch { /* ignore fallback errors */ }
    }
    // No fallback available — skip
    if (currentProbe < probes.length - 1) {
      setCurrentProbe(currentProbe + 1)
    } else {
      handleRectify(answers)
    }
  }

  const handleRectify = async (events) => {
    setStep('computing')
    setLoading(true)
    try {
      const pob = birthData?.pob
      const res = await runBTRRectify({
        dob: birthData?.dob,
        tob: birthData?.tob,
        pob: pob,
        ayanamsha: birthData?.ayanamsha || 'Lahiri',
        session_id: sessionId,
        events: events,
      })
      setResult(res)
      // If conflicts exist, show clarification step first
      if (res.needs_clarification && res.conflicts?.length > 0) {
        setStep('clarification')
      } else {
        setStep('result')
      }
    } catch (e) {
      setError('Rectification failed: ' + (e?.response?.data?.detail || e.message))
      setStep('probing')
    } finally {
      setLoading(false)
    }
  }

  const renderProbeInput = (probe) => {
    if (probe.answer_type === 'choice') {
      return (
        <div className="space-y-2">
          {(probe.options || []).map(opt => (
            <button
              key={opt}
              onClick={() => handleAnswer(probe, { choice: opt })}
              className="w-full text-left px-4 py-3 rounded-xl border border-outline-variant/30 bg-surface-container hover:border-primary hover:bg-primary/5 transition-all text-sm font-body"
            >
              {opt}
            </button>
          ))}
        </div>
      )
    }

    if (probe.answer_type === 'year') {
      return <YearInput onSubmit={(year) => handleAnswer(probe, { year: parseInt(year) })} required />
    }

    if (probe.answer_type === 'year_optional') {
      return (
        <div className="space-y-2">
          <YearInput onSubmit={(year) => handleAnswer(probe, { year: parseInt(year) })} />
          <button
            onClick={() => handleAnswer(probe, { year: null, skipped: true })}
            className="w-full py-2 text-xs text-on-surface-variant border border-outline-variant/20 rounded-xl hover:bg-surface-container transition-all"
          >
            This didn't happen / I don't remember
          </button>
        </div>
      )
    }

    if (probe.answer_type === 'gender_year') {
      return <GenderYearInput onSubmit={(gender, year) => handleAnswer(probe, { gender, year: parseInt(year) })} />
    }

    // Default: text
    return <YearInput onSubmit={(year) => handleAnswer(probe, { year: parseInt(year) })} />
  }

  return (
    <div className="bg-surface-container-low rounded-2xl shadow-card overflow-hidden">
      {/* Header */}
      <div className="px-5 py-4 bg-gradient-to-r from-primary/10 to-secondary/10 border-b border-outline-variant/20">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-full bg-primary-container flex items-center justify-center">
            <Clock size={16} className="text-on-primary-container" />
          </div>
          <div>
            <h3 className="text-on-surface font-headline text-sm font-semibold">Birth Time Rectification</h3>
            <p className="text-on-surface-variant text-[11px] font-label">
              {step === 'intro' ? 'Verify your exact birth time with 5 quick questions' :
               step === 'probing' ? `Question ${currentProbe + 1} of ${probes.length}` :
               step === 'computing' ? 'Synchronizing chart with your life events...' :
               'Rectification complete'}
            </p>
          </div>
        </div>
        {step === 'probing' && (
          <div className="mt-3 h-1.5 bg-surface-container rounded-full overflow-hidden">
            <motion.div
              className="h-full bg-primary rounded-full"
              initial={{ width: 0 }}
              animate={{ width: `${((currentProbe + 1) / probes.length) * 100}%` }}
              transition={{ duration: 0.3 }}
            />
          </div>
        )}
      </div>

      {/* Chat body */}
      <div className="px-5 py-4 max-h-[500px] overflow-y-auto space-y-4">
        <AnimatePresence mode="wait">

          {/* INTRO */}
          {step === 'intro' && (
            <motion.div key="intro" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <div className="bg-surface-container rounded-xl p-4 mb-3">
                <p className="text-on-surface text-sm font-body mb-2">
                  Hospital birth times are often rounded to the nearest 5-15 minutes. Even a 3-minute shift
                  can change your Navamsa (D9) and Dashamsa (D10) charts entirely.
                </p>
                <p className="text-on-surface-variant text-xs font-body">
                  Answer {probes.length || '4-5'} questions about your life events, and we'll mathematically
                  triangulate your exact birth time using divisional chart analysis.
                </p>
              </div>

              <div className="flex gap-2">
                <button
                  onClick={handleStart}
                  disabled={loading}
                  className="flex-[2] py-3 btn-primary flex items-center justify-center gap-2 text-sm"
                >
                  {loading ? <><Loader2 size={14} className="animate-spin" /> Loading...</> :
                   <>Verify my birth time <ChevronRight size={14} /></>}
                </button>
                <button
                  onClick={onSkip}
                  className="flex-1 py-3 rounded-xl border border-outline-variant/30 text-on-surface-variant text-xs hover:border-outline-variant transition-all"
                >
                  Skip
                </button>
              </div>
            </motion.div>
          )}

          {/* PROBING */}
          {step === 'probing' && probes[currentProbe] && (
            <motion.div
              key={`probe-${currentProbe}`}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
            >
              {/* Previous answers as chat bubbles */}
              {answers.map((a, i) => (
                <div key={i} className="mb-3">
                  <div className="text-[10px] text-on-surface-variant mb-1 font-label">
                    {probes[i]?.question?.split('?')[0]}?
                  </div>
                  <div className="inline-block bg-primary-container/40 rounded-xl px-3 py-1.5 text-xs text-on-surface font-body">
                    {JSON.stringify(a.user_answer).replace(/[{}"]/g, '').replace(/,/g, ', ')}
                  </div>
                </div>
              ))}

              {/* Current question */}
              <div className="bg-surface-container rounded-xl p-4 mb-3">
                <p className="text-on-surface text-sm font-body font-medium mb-1">
                  {probes[currentProbe].question}
                </p>
                <p className="text-on-surface-variant/60 text-[10px] font-label">
                  {probes[currentProbe].why}
                </p>
              </div>

              {renderProbeInput(probes[currentProbe])}

              <button
                onClick={handleSkipProbe}
                className="w-full mt-2 py-2 text-[11px] text-on-surface-variant hover:text-on-surface transition-colors"
              >
                Skip this question
              </button>
            </motion.div>
          )}

          {/* COMPUTING */}
          {step === 'computing' && (
            <motion.div key="computing" initial={{ opacity: 0 }} animate={{ opacity: 1 }}
              className="text-center py-8"
            >
              <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-primary-container/50 flex items-center justify-center">
                <Loader2 size={24} className="animate-spin text-primary" />
              </div>
              <p className="text-on-surface font-headline text-sm mb-1">Synchronizing Chart...</p>
              <p className="text-on-surface-variant text-xs font-body">
                Computing 31 charts across a 30-minute window and triangulating your exact birth time.
              </p>
            </motion.div>
          )}

          {/* CLARIFICATION — LLM re-probing on conflict (BTRarch Run 5) */}
          {step === 'clarification' && result?.conflicts?.length > 0 && (
            <motion.div key="clarification" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <div className="bg-secondary-container/20 rounded-xl p-4 mb-3 border border-secondary/20">
                <div className="flex items-center gap-2 mb-2">
                  <MessageCircle size={16} className="text-secondary" />
                  <span className="text-on-surface font-headline text-sm font-semibold">Memory Conflict Detected</span>
                </div>
                <p className="text-on-surface-variant text-xs font-body mb-3">
                  Some of your answers conflict with chart timing. A small clarification can improve accuracy.
                </p>
              </div>

              {result.conflicts.map((conflict, i) => (
                <div key={i} className="bg-surface-container rounded-xl p-4 mb-3">
                  <p className="text-on-surface text-sm font-body font-medium mb-2">
                    {conflict.clarification}
                  </p>
                  <div className="space-y-2">
                    {(conflict.options || []).map((opt, j) => (
                      <button
                        key={j}
                        onClick={() => {
                          // Update the answer and re-run rectification
                          const updatedAnswers = answers.map(a =>
                            a.event_type === conflict.event_type
                              ? { ...a, user_answer: { ...a.user_answer, clarified: opt } }
                              : a
                          )
                          setAnswers(updatedAnswers)
                          handleRectify(updatedAnswers)
                        }}
                        className="w-full text-left px-4 py-2.5 rounded-xl border border-outline-variant/30 bg-surface hover:border-primary hover:bg-primary/5 transition-all text-xs font-body"
                      >
                        {opt}
                      </button>
                    ))}
                  </div>
                </div>
              ))}

              <button
                onClick={() => setStep('result')}
                className="w-full py-2 text-[11px] text-on-surface-variant hover:text-on-surface transition-colors"
              >
                Skip clarification — use current result
              </button>
            </motion.div>
          )}

          {/* RESULT */}
          {step === 'result' && result && (
            <motion.div key="result" initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }}>
              <div className={`rounded-xl p-5 mb-3 ${
                result.confidence >= 0.9 ? 'bg-tertiary-container/30 border border-tertiary/30' :
                result.confidence >= 0.7 ? 'bg-secondary-container/30 border border-secondary/30' :
                'bg-surface-container border border-outline-variant/30'
              }`}>
                {/* Confidence badge */}
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    {result.confidence >= 0.9 ? (
                      <CheckCircle size={18} className="text-tertiary" />
                    ) : (
                      <AlertTriangle size={18} className="text-secondary" />
                    )}
                    <span className="text-on-surface font-headline text-sm font-semibold">
                      {result.confidence >= 0.9 ? 'Chart Verified' :
                       result.confidence >= 0.7 ? 'Likely Adjustment' :
                       'Low Confidence'}
                    </span>
                  </div>
                  <span className={`px-2 py-0.5 rounded-full text-[10px] font-label font-bold ${
                    result.confidence >= 0.9 ? 'bg-tertiary/20 text-tertiary' :
                    result.confidence >= 0.7 ? 'bg-secondary/20 text-secondary' :
                    'bg-outline-variant/20 text-on-surface-variant'
                  }`}>
                    {Math.round(result.confidence * 100)}% confidence
                  </span>
                </div>

                {/* Time comparison */}
                <div className="grid grid-cols-2 gap-3 mb-3">
                  <div className="bg-surface/50 rounded-lg p-3 text-center">
                    <div className="text-[10px] text-on-surface-variant font-label mb-1">Stated Time</div>
                    <div className="text-on-surface font-headline text-lg">{result.stated_time}</div>
                  </div>
                  <div className="bg-surface/50 rounded-lg p-3 text-center">
                    <div className="text-[10px] text-on-surface-variant font-label mb-1">Rectified Time</div>
                    <div className="text-primary font-headline text-lg font-bold">{result.rectified_time}</div>
                  </div>
                </div>

                <div className="text-center mb-3">
                  <span className="text-on-surface-variant text-xs font-body">
                    Shift: <strong className="text-on-surface">{result.shift_minutes > 0 ? '+' : ''}{result.shift_minutes} minutes</strong>
                    {' '} | {result.events_satisfied}/{result.events_used} events satisfied
                  </span>
                </div>

                {result.events_dropped?.length > 0 && (
                  <p className="text-[10px] text-on-surface-variant/60 font-label">
                    Dropped (memory conflict): {result.events_dropped.join(', ')}
                  </p>
                )}
              </div>

              {result.gold_standard && (
                <div className="flex items-center gap-1.5 mb-3 px-2">
                  <CheckCircle size={12} className="text-tertiary" />
                  <span className="text-[10px] text-tertiary font-label font-bold">Gold Standard — this chart will improve ML predictions for everyone</span>
                </div>
              )}

              <div className="flex gap-2">
                <button
                  onClick={async () => {
                    // If time shifted and no recomputed chart yet, trigger recomputation
                    if (result.shift_minutes !== 0 && !result.recomputed_chart) {
                      setLoading(true)
                      try {
                        const res = await runBTRRectify({
                          dob: birthData?.dob,
                          tob: birthData?.tob,
                          pob: birthData?.pob,
                          ayanamsha: birthData?.ayanamsha || 'Lahiri',
                          session_id: sessionId,
                          events: answers,
                          apply: true,
                        })
                        setResult(res)
                        // Apply to store: updates chart, birthData.tob, invalidates report
                        if (res.recomputed_chart) {
                          applyRectification(res.rectified_time, res.recomputed_chart)
                        }
                        setBTRResult(res)
                      } catch (err) {
                        setError('Failed to apply: ' + (err?.message || 'unknown'))
                      }
                      setLoading(false)
                    } else {
                      // No shift or already recomputed — just save result
                      setBTRResult(result)
                      if (result.recomputed_chart) {
                        applyRectification(result.rectified_time, result.recomputed_chart)
                      }
                    }
                    onComplete && onComplete(result)
                  }}
                  disabled={loading}
                  className="flex-[2] py-3 btn-primary text-sm disabled:opacity-60"
                >
                  {loading ? <><Loader2 size={14} className="animate-spin" /> Applying...</> :
                   result.shift_minutes === 0 ? 'Confirm — chart is accurate' : 'Apply rectified time'}
                </button>
                <button
                  onClick={() => { setStep('intro'); setAnswers([]); setCurrentProbe(0); setResult(null) }}
                  className="flex-1 py-3 rounded-xl border border-outline-variant/30 text-on-surface-variant text-xs hover:border-outline-variant transition-all flex items-center justify-center gap-1"
                >
                  <RotateCcw size={12} /> Retry
                </button>
              </div>
            </motion.div>
          )}

        </AnimatePresence>

        {error && (
          <div className="bg-error-container/30 rounded-xl p-3 mt-2">
            <p className="text-error text-xs font-body">{error}</p>
          </div>
        )}

        <div ref={chatEndRef} />
      </div>
    </div>
  )
}


// ── Helper input components ──

function YearInput({ onSubmit, required = false }) {
  const [year, setYear] = useState('')

  return (
    <div className="flex gap-2">
      <input
        type="number"
        placeholder="Enter year (e.g. 2018)"
        min="1950" max="2026"
        value={year}
        onChange={e => setYear(e.target.value)}
        className="flex-1 bg-surface-container border border-outline-variant/30 rounded-xl px-4 py-3 text-on-surface text-sm font-body placeholder:text-on-surface-variant/50 focus:outline-none focus:border-primary"
        onKeyDown={e => e.key === 'Enter' && year && onSubmit(year)}
      />
      <button
        onClick={() => year && onSubmit(year)}
        disabled={!year}
        className="px-5 py-3 btn-primary text-sm disabled:opacity-40"
      >
        OK
      </button>
    </div>
  )
}

function GenderYearInput({ onSubmit }) {
  const [gender, setGender] = useState('')
  const [year, setYear] = useState('')

  return (
    <div className="space-y-3">
      <div className="flex gap-2">
        {['Male', 'Female'].map(g => (
          <button
            key={g}
            onClick={() => setGender(g.toLowerCase())}
            className={`flex-1 py-2.5 rounded-xl border text-sm font-body transition-all ${
              gender === g.toLowerCase()
                ? 'border-primary bg-primary/5 text-primary font-medium'
                : 'border-outline-variant/30 text-on-surface-variant hover:border-outline-variant'
            }`}
          >
            {g}
          </button>
        ))}
      </div>
      <div className="flex gap-2">
        <input
          type="number"
          placeholder="Birth year of child"
          min="1970" max="2026"
          value={year}
          onChange={e => setYear(e.target.value)}
          className="flex-1 bg-surface-container border border-outline-variant/30 rounded-xl px-4 py-3 text-on-surface text-sm font-body placeholder:text-on-surface-variant/50 focus:outline-none focus:border-primary"
        />
        <button
          onClick={() => gender && year && onSubmit(gender, year)}
          disabled={!gender || !year}
          className="px-5 py-3 btn-primary text-sm disabled:opacity-40"
        >
          OK
        </button>
      </div>
    </div>
  )
}
