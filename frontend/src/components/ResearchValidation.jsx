import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useStore } from '../store'
import { api } from '../lib/api'
import { CheckCircle, XCircle, MinusCircle, ChevronRight, Sparkles, Globe, Briefcase, Compass, Baby, Heart, Activity, GraduationCap, Users, Home, Calendar, MapPin, Brain, DollarSign, Flame, Star } from 'lucide-react'

/**
 * Interactive Research Validation — the user confirms/denies chart predictions.
 * This builds their observable profile and feeds the learning system.
 *
 * Shown BEFORE the report on /reports, or as a standalone card on /chart.
 */
export default function ResearchValidation({ researchFindings, compact = false, onBTRTrigger = null }) {
  const { sessionId, chartDigest, birthData } = useStore()
  const [currentQ, setCurrentQ] = useState(0)
  const [answers, setAnswers] = useState({})
  const [submitted, setSubmitted] = useState(false)
  const [result, setResult] = useState(null)
  const [showDetail, setShowDetail] = useState(null)
  const [detailText, setDetailText] = useState('')

  if (!researchFindings || submitted) {
    if (submitted && result) {
      const showBTRHint = result.accuracy_pct < 60 && birthData?.source_reliability !== 'hospital_record' && onBTRTrigger
      return (
        <div className="mb-4 rounded-xl border border-tertiary/20 overflow-hidden">
          <div className="p-3 bg-tertiary-container/15">
            <div className="flex items-center gap-2">
              <CheckCircle size={14} className="text-tertiary" />
              <span className="text-xs text-tertiary font-label font-bold">
                Profile updated — {result.accuracy_pct}% prediction accuracy
              </span>
            </div>
            <div className="flex gap-3 mt-1.5">
              <span className="text-[10px] text-on-surface-variant">{result.accuracy?.correct || 0} correct</span>
              <span className="text-[10px] text-on-surface-variant">{result.accuracy?.partial || 0} partial</span>
              <span className="text-[10px] text-on-surface-variant">{result.accuracy?.wrong || 0} wrong</span>
            </div>
          </div>
          {showBTRHint && (
            <div className="p-3 bg-secondary-container/10 border-t border-secondary/10">
              <p className="text-[10px] text-on-surface-variant font-body mb-2">
                Low accuracy may indicate your birth time needs refinement. The answers you gave can help triangulate a more precise time.
              </p>
              <button
                onClick={() => onBTRTrigger && onBTRTrigger()}
                className="w-full py-2 bg-secondary text-on-secondary rounded-lg text-xs font-label font-medium hover:opacity-90 transition-opacity"
              >
                Refine Birth Time Using Your Answers
              </button>
            </div>
          )}
        </div>
      )
    }
    return null
  }

  // Build questions from research findings
  const questions = buildQuestions(researchFindings)
  if (!questions.length) return null

  const handleAnswer = (qid, answer) => {
    setAnswers(prev => ({ ...prev, [qid]: { answer, detail: '' } }))
    // If "partial" or "no", show detail input
    if (answer !== 'yes') {
      setShowDetail(qid)
    } else {
      setShowDetail(null)
      // Auto-advance
      if (currentQ < questions.length - 1) {
        setTimeout(() => setCurrentQ(currentQ + 1), 300)
      }
    }
  }

  const handleDetailSubmit = (qid) => {
    setAnswers(prev => ({
      ...prev,
      [qid]: { ...prev[qid], detail: detailText }
    }))
    setShowDetail(null)
    setDetailText('')
    if (currentQ < questions.length - 1) {
      setTimeout(() => setCurrentQ(currentQ + 1), 300)
    }
  }

  const handleSubmitAll = async () => {
    const formatted = Object.entries(answers).map(([qid, a]) => ({
      question_id: qid,
      answer: a.answer,
      detail: a.detail || '',
    }))
    try {
      const res = await api.post('/api/research/validate', {
        session_id: sessionId,
        answers: formatted,
        chart_data: chartDigest,
      }).then(r => r.data)
      setResult(res)
      setSubmitted(true)
    } catch (e) {
      console.error('Validation save failed:', e)
      setSubmitted(true)
      setResult({ accuracy_pct: 0, accuracy: { correct: 0, partial: 0, wrong: 0 } })
    }
  }

  const answeredCount = Object.keys(answers).length
  const allAnswered = answeredCount >= questions.length

  // Compact mode — single card with all questions stacked
  if (compact) {
    return (
      <div className="mb-4 bg-surface-container-low rounded-xl border border-outline-variant/20 overflow-hidden">
        <div className="px-3 py-2 bg-primary-container/10 border-b border-outline-variant/10 flex items-center justify-between">
          <div className="flex items-center gap-1.5">
            <Sparkles size={12} className="text-primary" />
            <p className="text-[11px] font-label font-semibold text-primary">Verify Your Chart</p>
          </div>
          <span className="text-[9px] text-on-surface-variant font-label">{answeredCount}/{questions.length}</span>
        </div>
        <div className="p-3 space-y-3">
          {questions.map((q, i) => (
            <CompactQuestion
              key={q.id}
              question={q}
              answer={answers[q.id]}
              onAnswer={(ans) => handleAnswer(q.id, ans)}
              showDetail={showDetail === q.id}
              detailText={detailText}
              onDetailChange={setDetailText}
              onDetailSubmit={() => handleDetailSubmit(q.id)}
            />
          ))}
          {allAnswered && (
            <button onClick={handleSubmitAll}
              className="w-full py-2.5 btn-primary text-xs flex items-center justify-center gap-1.5">
              <CheckCircle size={12} /> Save & Build Profile
            </button>
          )}
        </div>
      </div>
    )
  }

  // Full mode — step-by-step conversational
  const q = questions[currentQ]

  return (
    <div className="mb-4 bg-surface-container-low rounded-xl border border-primary/20 overflow-hidden">
      {/* Header */}
      <div className="px-4 py-3 bg-gradient-to-r from-primary/10 to-tertiary/10 border-b border-outline-variant/10">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-headline font-semibold text-on-surface">Verify Your Chart</p>
            <p className="text-[10px] text-on-surface-variant font-body">
              Confirm these predictions to build your profile & improve accuracy
            </p>
          </div>
          <span className="text-[10px] text-primary font-label font-bold">
            {answeredCount}/{questions.length}
          </span>
        </div>
        {/* Progress */}
        <div className="mt-2 h-1 bg-surface-container rounded-full overflow-hidden">
          <motion.div
            className="h-full bg-primary rounded-full"
            animate={{ width: `${(answeredCount / questions.length) * 100}%` }}
          />
        </div>
      </div>

      {/* Questions */}
      <div className="p-4">
        <AnimatePresence mode="wait">
          {/* Previous answers */}
          {Object.entries(answers).map(([qid, a]) => {
            const prevQ = questions.find(q => q.id === qid)
            if (!prevQ) return null
            return (
              <div key={qid} className="mb-2 flex items-center gap-2">
                {a.answer === 'yes' ? <CheckCircle size={12} className="text-tertiary flex-shrink-0" /> :
                 a.answer === 'partial' ? <MinusCircle size={12} className="text-secondary flex-shrink-0" /> :
                 <XCircle size={12} className="text-error flex-shrink-0" />}
                <span className="text-[10px] text-on-surface-variant font-body">{prevQ.shortLabel}: {a.answer}</span>
                {a.detail && <span className="text-[9px] text-on-surface-variant/60">({a.detail})</span>}
              </div>
            )
          })}

          {/* Current question */}
          {!allAnswered && q && (
            <motion.div key={q.id} initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
              <div className="bg-surface-container rounded-xl p-4 mb-3">
                <div className="flex items-start gap-2.5 mb-2">
                  <div className="w-8 h-8 rounded-full bg-primary-container/50 flex items-center justify-center flex-shrink-0">
                    {q.icon}
                  </div>
                  <div>
                    <p className="text-sm font-body font-medium text-on-surface">{q.question}</p>
                    <p className="text-xs text-primary font-body font-semibold mt-1">{q.prediction}</p>
                  </div>
                </div>
              </div>

              {/* Answer buttons */}
              <div className="flex gap-2 mb-2">
                <button onClick={() => handleAnswer(q.id, 'yes')}
                  className={`flex-1 py-2.5 rounded-xl border text-xs font-label font-medium transition-all flex items-center justify-center gap-1 ${
                    answers[q.id]?.answer === 'yes' ? 'border-tertiary bg-tertiary-container/30 text-tertiary' : 'border-outline-variant/30 text-on-surface-variant hover:border-tertiary'}`}>
                  <CheckCircle size={12} /> Yes, accurate
                </button>
                <button onClick={() => handleAnswer(q.id, 'partial')}
                  className={`flex-1 py-2.5 rounded-xl border text-xs font-label font-medium transition-all flex items-center justify-center gap-1 ${
                    answers[q.id]?.answer === 'partial' ? 'border-secondary bg-secondary-container/30 text-secondary' : 'border-outline-variant/30 text-on-surface-variant hover:border-secondary'}`}>
                  <MinusCircle size={12} /> Partially
                </button>
                <button onClick={() => handleAnswer(q.id, 'no')}
                  className={`flex-1 py-2.5 rounded-xl border text-xs font-label font-medium transition-all flex items-center justify-center gap-1 ${
                    answers[q.id]?.answer === 'no' ? 'border-error bg-error-container/30 text-error' : 'border-outline-variant/30 text-on-surface-variant hover:border-error'}`}>
                  <XCircle size={12} /> No
                </button>
              </div>

              {/* Detail input (for partial/no) */}
              {showDetail === q.id && (
                <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}>
                  <div className="flex gap-2">
                    <input
                      type="text"
                      placeholder={q.detailPlaceholder || "What's the actual situation?"}
                      value={detailText}
                      onChange={e => setDetailText(e.target.value)}
                      className="flex-1 text-xs px-3 py-2 bg-surface-container border border-outline-variant/30 rounded-xl text-on-surface font-body focus:border-primary focus:outline-none"
                      onKeyDown={e => e.key === 'Enter' && handleDetailSubmit(q.id)}
                      autoFocus
                    />
                    <button onClick={() => handleDetailSubmit(q.id)}
                      className="px-3 py-2 btn-primary text-xs">
                      OK
                    </button>
                  </div>
                </motion.div>
              )}

              {/* Skip */}
              {!answers[q.id] && (
                <button onClick={() => { setCurrentQ(currentQ + 1) }}
                  className="w-full mt-1 py-1.5 text-[10px] text-on-surface-variant hover:text-on-surface transition-colors">
                  Skip this question
                </button>
              )}
            </motion.div>
          )}

          {/* All done — submit */}
          {allAnswered && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <button onClick={handleSubmitAll}
                className="w-full py-3 btn-primary text-sm flex items-center justify-center gap-2">
                <CheckCircle size={14} /> Save Profile & Continue to Report
              </button>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}


// ── Compact inline question ──

function CompactQuestion({ question, answer, onAnswer, showDetail, detailText, onDetailChange, onDetailSubmit }) {
  return (
    <div className="border-b border-outline-variant/10 pb-2 last:border-0 last:pb-0">
      <div className="flex items-start gap-2 mb-1.5">
        <div className="w-5 h-5 rounded-full bg-primary-container/30 flex items-center justify-center flex-shrink-0 mt-0.5">
          {question.icon}
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-[11px] text-on-surface font-body">{question.question}</p>
          <p className="text-[10px] text-primary font-body font-medium">{question.prediction}</p>
        </div>
      </div>

      {!answer ? (
        <div className="flex gap-1.5 ml-7">
          <button onClick={() => onAnswer('yes')}
            className="px-2 py-1 text-[9px] bg-tertiary-container/20 text-tertiary rounded-full hover:bg-tertiary-container/40 font-label">
            Yes
          </button>
          <button onClick={() => onAnswer('partial')}
            className="px-2 py-1 text-[9px] bg-secondary-container/20 text-secondary rounded-full hover:bg-secondary-container/40 font-label">
            Partly
          </button>
          <button onClick={() => onAnswer('no')}
            className="px-2 py-1 text-[9px] bg-error-container/20 text-error rounded-full hover:bg-error-container/40 font-label">
            No
          </button>
        </div>
      ) : (
        <div className="ml-7 flex items-center gap-1.5">
          {answer.answer === 'yes' ? <CheckCircle size={10} className="text-tertiary" /> :
           answer.answer === 'partial' ? <MinusCircle size={10} className="text-secondary" /> :
           <XCircle size={10} className="text-error" />}
          <span className="text-[9px] text-on-surface-variant capitalize">{answer.answer}</span>
          {answer.detail && <span className="text-[8px] text-on-surface-variant/60">— {answer.detail}</span>}
        </div>
      )}

      {showDetail && (
        <div className="ml-7 mt-1 flex gap-1">
          <input type="text" placeholder="What actually happened?"
            value={detailText} onChange={e => onDetailChange(e.target.value)}
            className="flex-1 text-[10px] px-2 py-1 bg-surface-container border border-outline-variant/30 rounded-lg text-on-surface font-body"
            onKeyDown={e => e.key === 'Enter' && onDetailSubmit()} autoFocus />
          <button onClick={onDetailSubmit}
            className="px-2 py-1 text-[9px] bg-primary text-on-primary rounded-lg font-label">OK</button>
        </div>
      )}
    </div>
  )
}


// ── Timing helper ──
function formatTiming(windows) {
  if (!windows?.length) return ''
  const w = windows[0]
  const start = w.start?.slice(0, 4) || '?'  // Just year
  const end = w.end?.slice(0, 4) || '?'
  const era = w.era === 'PAST' ? 'predicted around' : w.era === 'CURRENT' ? 'happening now' : 'expected around'
  const age = w.start_age && w.end_age ? ` (ages ${Math.round(w.start_age)}-${Math.round(w.end_age)})` : ''
  return ` ${era} ${start}-${end} during ${w.md}-${w.ad}${age}`
}

function formatPromotion(windows) {
  if (!windows?.length) return ''
  const w = windows[0]
  const start = w.start?.slice(0, 4) || '?'
  const end = w.end?.slice(0, 4) || '?'
  return ` Best window: ${start}-${end} (${w.md}-${w.ad}, ${w.level})`
}

// ── Build questions from research findings ──

function buildQuestions(rf) {
  const questions = []
  const weights = rf.meta?.relevance_weights || {}
  const rw = (key) => weights[key] || 0.5

  if (rf.q1_foreign?.score >= 2) {
    const migTiming = rf.q1_foreign.migration_timing?.[0]
    const citTiming = rf.q1_foreign.citizenship_windows?.[0]
    const timingHint = migTiming ? ` Migration likely around ${migTiming.start?.slice(0,7) || '?'} to ${migTiming.end?.slice(0,7) || '?'} (${migTiming.md}-${migTiming.ad})` :
                       citTiming ? ` Citizenship window: ${citTiming.start?.slice(0,7) || '?'} to ${citTiming.end?.slice(0,7) || '?'}` : ''
    questions.push({
      id: 'q1_foreign',
      icon: <Globe size={14} className="text-primary" />,
      shortLabel: 'Foreign',
      question: `Have you lived abroad for extended periods?${timingHint ? '' : ''}`,
      prediction: `Chart says: ${rf.q1_foreign.verdict} (score ${rf.q1_foreign.score}/14).${timingHint}`,
      detailPlaceholder: 'Which country? What year did you move?',
    })
  }

  if (rf.q2_career) {
    const promoHint = formatPromotion(rf.q2_career.promotion_windows)
    questions.push({
      id: 'q2_career',
      icon: <Briefcase size={14} className="text-primary" />,
      shortLabel: 'Career',
      question: `Does this career description match you?`,
      prediction: `Ceiling: ${rf.q2_career.career_ceiling?.slice(0, 60)}. Domain: ${rf.q2_career.career_domain || 'general'}.${promoHint}`,
      detailPlaceholder: 'What do you do? When was your biggest promotion?',
    })
  }

  if (rf.q3_direction?.primary) {
    questions.push({
      id: 'q3_direction',
      icon: <Compass size={14} className="text-primary" />,
      shortLabel: 'Direction',
      question: `If you relocated, was it towards the ${rf.q3_direction.primary.direction}?`,
      prediction: `Primary: ${rf.q3_direction.primary.direction} (${rf.q3_direction.primary.regions?.slice(0, 40)})`,
      detailPlaceholder: 'Which city/country did you move to?',
    })
  }

  if (rf.q4_children && rf.meta?.relevance_weights?.q4_children >= 0.6) {
    questions.push({
      id: 'q4_children',
      icon: <Baby size={14} className="text-primary" />,
      shortLabel: 'Children',
      question: 'Does the children prediction match?',
      prediction: `Count: ${rf.q4_children.count?.range}. ${rf.q4_children.gender_tendency}.${formatTiming(rf.q4_children.timing_windows)}`,
      detailPlaceholder: 'How many? Gender of first? Year born?',
    })
  }

  if (rf.q5_partner) {
    const syllable = rf.q5_partner.name_syllable?.syllable
    const nature = rf.q5_partner.character?.nature || '?'
    questions.push({
      id: 'q5_partner',
      icon: <Heart size={14} className="text-primary" />,
      shortLabel: 'Partner',
      question: syllable
        ? `Does your partner's name start with '${syllable}'? Nature: ${nature}?`
        : `Is your partner ${nature}?`,
      prediction: `Name: '${syllable || '?'}'. ${rf.q5_partner.financial_impact?.verdict}. ${rf.q5_partner.partner_origin}`,
      detailPlaceholder: "Partner's name? Profession?",
    })
  }

  // ── Q6-Q14: Expanded profiling (from BTRarch + v2 framework) ──

  if (rf.q6_health && rw('q6_health') >= 0.6) {
    questions.push({
      id: 'q6_health',
      icon: <Activity size={14} className="text-primary" />,
      shortLabel: 'Health',
      question: `Have you had major surgery, injury, or chronic health issues?`,
      prediction: `Vulnerability: ${rf.q6_health.vulnerability}. ${(rf.q6_health.issues || []).slice(0, 2).join('; ') || 'No major issues detected'}.${formatTiming(rf.q6_health.timing_windows)}`,
      detailPlaceholder: 'What happened? What year?',
    })
  }

  if (rf.q7_education && rw('q7_education') >= 0.5) {
    questions.push({
      id: 'q7_education',
      icon: <GraduationCap size={14} className="text-primary" />,
      shortLabel: 'Education',
      question: 'Did you change study fields or face academic breaks?',
      prediction: `Strength: ${rf.q7_education.education_strength}. ${(rf.q7_education.disruptions || []).slice(0, 2).join('; ') || 'Smooth academic path indicated'}`,
      detailPlaceholder: 'What field? Year of change?',
    })
  }

  if (rf.q8_parents && rw('q8_parents') >= 0.7) {
    const father = rf.q8_parents.father?.[0] || 'stable'
    const mother = rf.q8_parents.mother?.[0] || 'stable'
    questions.push({
      id: 'q8_parents',
      icon: <Users size={14} className="text-primary" />,
      shortLabel: 'Parents',
      question: 'Did parents experience major career shifts or health issues?',
      prediction: `Father: ${father}. Mother: ${mother}`,
      detailPlaceholder: 'What happened? Year?',
    })
  }

  if (rf.q9_property && rw('q9_property') >= 0.6) {
    questions.push({
      id: 'q9_property',
      icon: <Home size={14} className="text-primary" />,
      shortLabel: 'Property',
      question: 'Have you purchased a home or major property?',
      prediction: `Property: ${rf.q9_property.property_strength}. ${(rf.q9_property.indicators || []).slice(0, 2).join('; ')}.${formatTiming(rf.q9_property.timing_windows)}`,
      detailPlaceholder: 'What year? Type of property?',
    })
  }

  if (rf.q10_marriage_timing?.windows?.length && rw('q10_marriage_timing') >= 0.5) {
    const best = rf.q10_marriage_timing.windows[0]
    questions.push({
      id: 'q10_marriage_timing',
      icon: <Calendar size={14} className="text-primary" />,
      shortLabel: 'Marriage Year',
      question: `Chart suggests marriage timing in ${best.md}-${best.ad} period. Correct?`,
      prediction: `Best window: ${best.start || '?'} to ${best.end || '?'} (${best.level})`,
      detailPlaceholder: 'Actual marriage year?',
    })
  }

  if (rf.q11_relocation && rw('q11_relocation') >= 0.6 && rf.q11_relocation.relocation_likely) {
    questions.push({
      id: 'q11_relocation',
      icon: <MapPin size={14} className="text-primary" />,
      shortLabel: 'Relocation',
      question: 'Did you relocate to a new city or country?',
      prediction: `${(rf.q11_relocation.indicators || []).slice(0, 2).join('; ') || 'Relocation indicated'}.${formatTiming(rf.q11_relocation.timing_windows)}`,
      detailPlaceholder: 'Where? Year?',
    })
  }

  if (rf.q12_personality) {
    questions.push({
      id: 'q12_personality',
      icon: <Brain size={14} className="text-primary" />,
      shortLabel: 'Personality',
      question: 'Does this personality match you?',
      prediction: rf.q12_personality.description || 'Unknown',
      detailPlaceholder: 'How would you describe yourself?',
    })
  }

  if (rf.q13_financial && rw('q13_financial') >= 0.6) {
    questions.push({
      id: 'q13_financial',
      icon: <DollarSign size={14} className="text-primary" />,
      shortLabel: 'Finance',
      question: 'Have you had significant financial gains or losses?',
      prediction: `Wealth: ${rf.q13_financial.wealth_strength}. ${(rf.q13_financial.indicators || []).slice(0, 2).join('; ')}.${formatTiming(rf.q13_financial.timing_windows)}`,
      detailPlaceholder: 'Year of biggest financial gain/loss?',
    })
  }

  if (rf.q14_spiritual && rw('q14_spiritual') >= 0.5 && rf.q14_spiritual.transformation_intensity !== 'LOW') {
    questions.push({
      id: 'q14_spiritual',
      icon: <Flame size={14} className="text-primary" />,
      shortLabel: 'Crisis/Spiritual',
      question: 'Major life crisis, spiritual awakening, or transformative event?',
      prediction: `Transformation: ${rf.q14_spiritual.transformation_intensity}. ${(rf.q14_spiritual.indicators || []).slice(0, 2).join('; ')}.${formatTiming(rf.q14_spiritual.timing_windows)}`,
      detailPlaceholder: 'What happened? Year?',
    })
  }

  // ── Dasha-period predictions (testable timing claims) ──
  if (rf.dasha_predictions?.length) {
    const current = rf.dasha_predictions.find(p => p.is_current)
    if (current) {
      questions.push({
        id: `dasha_${current.domain}_current`,
        icon: <Star size={14} className="text-primary" />,
        shortLabel: `${current.domain} now`,
        question: `Current period ${current.md}-${current.ad}: ${current.prediction}. Accurate?`,
        prediction: `${current.star_display} ${current.prediction} (${current.delivery_pct}% delivery)`,
        detailPlaceholder: 'What is actually happening?',
      })
    }
  }

  return questions
}

