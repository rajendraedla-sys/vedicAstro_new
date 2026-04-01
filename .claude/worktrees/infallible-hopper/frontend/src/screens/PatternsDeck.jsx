import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence, useMotionValue, useTransform } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { useStore } from '../store'
import { swipePattern, getGeneratedPatterns } from '../lib/api'
import { ArrowRight, ArrowLeft, ArrowUp, Sparkles, RefreshCw } from 'lucide-react'

const DOMAIN_COLORS = {
  finances:      'text-green-400 bg-green-500/10 border-green-500/20',
  career:        'text-blue-400 bg-blue-500/10 border-blue-500/20',
  relationships: 'text-pink-400 bg-pink-500/10 border-pink-500/20',
  identity:      'text-amber-400 bg-amber-500/10 border-amber-500/20',
  health:        'text-red-400 bg-red-500/10 border-red-500/20',
  spirituality:  'text-purple-400 bg-purple-500/10 border-purple-500/20',
  family:        'text-orange-400 bg-orange-500/10 border-orange-500/20',
  creative:      'text-cyan-400 bg-cyan-500/10 border-cyan-500/20',
  rhythm:        'text-slate-400 bg-slate-500/10 border-slate-500/20',
}

const LOADING_STEPS = [
  'Reading your natal chart…',
  'Analysing planetary dignities…',
  'Mapping Rahu–Ketu axis…',
  'Studying active dasha themes…',
  'Crafting your personal patterns…',
]

export default function PatternsDeck() {
  const navigate = useNavigate()
  const { sessionId, setTrustScore, incrementPatterns, trustScore, hasChart } = useStore()

  const [cards, setCards]               = useState([])
  const [loading, setLoading]           = useState(true)
  const [loadingStep, setLoadingStep]   = useState(0)
  const [error, setError]               = useState(null)
  const [currentIndex, setCurrentIndex] = useState(0)
  const [lastFeedback, setLastFeedback] = useState(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const x       = useMotionValue(0)
  const rotate  = useTransform(x, [-150, 150], [-20, 20])
  const opacity = useTransform(x, [-200, 0, 200], [0.3, 1, 0.3])

  useEffect(() => {
    if (!hasChart || !sessionId) return
    let stepInterval = null
    let stepIdx = 0

    stepInterval = setInterval(() => {
      stepIdx = Math.min(stepIdx + 1, LOADING_STEPS.length - 1)
      setLoadingStep(stepIdx)
    }, 1800)

    getGeneratedPatterns(sessionId)
      .then(data => {
        clearInterval(stepInterval)
        setCards(data.cards || [])
        setLoading(false)
      })
      .catch(err => {
        clearInterval(stepInterval)
        setError('Could not generate your patterns. Please try again.')
        setLoading(false)
      })

    return () => clearInterval(stepInterval)
  }, [sessionId, hasChart])

  if (!hasChart) {
    return (
      <div className="min-h-screen pt-20 pb-24 px-4 flex flex-col items-center justify-center text-center">
        <p className="text-slate-400 mb-4">Complete your birth chart first.</p>
        <button
          onClick={() => navigate('/birth')}
          className="px-6 py-3 bg-cosmic-600 rounded-xl text-white text-sm font-medium"
        >
          Enter birth details
        </button>
      </div>
    )
  }

  if (loading) {
    return (
      <div className="min-h-screen pt-20 pb-24 px-4 flex flex-col items-center justify-center text-center gap-6">
        <div className="relative">
          <div className="w-16 h-16 rounded-full border-2 border-cosmic-500/30 border-t-cosmic-400 animate-spin" />
          <Sparkles size={20} className="absolute inset-0 m-auto text-cosmic-400" />
        </div>
        <div className="space-y-2">
          <p className="text-slate-200 font-medium text-sm">Generating your personal patterns</p>
          <AnimatePresence mode="wait">
            <motion.p
              key={loadingStep}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              className="text-slate-500 text-xs"
            >
              {LOADING_STEPS[loadingStep]}
            </motion.p>
          </AnimatePresence>
        </div>
        <p className="text-slate-600 text-xs max-w-xs">
          These cards are built directly from your natal planetary placements.
        </p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen pt-20 pb-24 px-4 flex flex-col items-center justify-center text-center gap-4">
        <p className="text-slate-400 text-sm">{error}</p>
        <button
          onClick={() => { setError(null); setLoading(true); setLoadingStep(0) }}
          className="flex items-center gap-2 px-5 py-2.5 bg-cosmic-600 rounded-xl text-white text-sm font-medium"
        >
          <RefreshCw size={14} /> Try again
        </button>
      </div>
    )
  }

  const card  = cards[currentIndex]
  const isDone = currentIndex >= cards.length

  const handleSwipe = async (direction) => {
    if (isSubmitting || !card) return
    setIsSubmitting(true)
    try {
      const result = await swipePattern({ session_id: sessionId, card_id: card.id, direction })
      setLastFeedback({ direction, trustDelta: result.trust_delta })
      setTrustScore(result.trust_score || trustScore)
      incrementPatterns()
      setTimeout(() => {
        setCurrentIndex(prev => prev + 1)
        setLastFeedback(null)
        x.set(0)
      }, 750)
    } catch {
      setCurrentIndex(prev => prev + 1)
      x.set(0)
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen pt-14 pb-24 px-4 max-w-lg mx-auto">
      <div className="pt-4 pb-2 flex items-center justify-between">
        <div>
          <h1 className="text-lg font-semibold text-slate-200">Life Patterns</h1>
          <p className="text-xs text-slate-500">Generated from your natal chart · Swipe to confirm</p>
        </div>
        <div className="text-xs text-slate-500 bg-slate-800/50 px-3 py-1.5 rounded-full">
          {Math.min(currentIndex, cards.length)}/{cards.length}
        </div>
      </div>

      <div className="w-full mb-3">
        <div className="h-1 bg-slate-800 rounded-full overflow-hidden">
          <div
            className="h-full bg-cosmic-500 rounded-full transition-all duration-500"
            style={{ width: cards.length ? `${(currentIndex / cards.length) * 100}%` : '0%' }}
          />
        </div>
      </div>

      <div className="relative flex flex-col items-center" style={{ minHeight: '360px' }}>
        {isDone ? (
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="glass-panel p-8 text-center w-full mt-4"
          >
            <div className="text-4xl mb-4">✦</div>
            <h2 className="text-slate-200 font-semibold text-lg mb-2">Pattern map complete</h2>
            <p className="text-slate-400 text-sm mb-6">
              Your responses have refined the planetary indicator map. The oracle now knows significantly more about you.
            </p>
            <div className="text-cosmic-400 text-sm font-medium mb-6">Trust score: {trustScore.toFixed(0)}/100</div>
            <button
              onClick={() => navigate('/oracle')}
              className="w-full py-3 rounded-xl bg-cosmic-600 hover:bg-cosmic-500 text-white font-medium text-sm flex items-center justify-center gap-2"
            >
              Enter the Oracle <ArrowRight size={16} />
            </button>
          </motion.div>
        ) : (
          <>
            {cards[currentIndex + 1] && (
              <div className="absolute top-4 w-[90%] h-64 glass-panel rounded-2xl scale-95 opacity-50 z-0" />
            )}

            <AnimatePresence>
              {card && (
                <motion.div
                  key={card.id}
                  drag="x"
                  dragConstraints={{ left: 0, right: 0 }}
                  style={{ x, rotate, opacity }}
                  onDragEnd={(_, info) => {
                    if (info.offset.x > 80)       handleSwipe('right')
                    else if (info.offset.x < -80) handleSwipe('left')
                  }}
                  className="swipe-card absolute top-0 w-full z-10 cursor-grab active:cursor-grabbing"
                  initial={{ scale: 0.95, opacity: 0 }}
                  animate={{ scale: 1, opacity: 1 }}
                  exit={{ opacity: 0, scale: 0.8 }}
                >
                  <div className="glass-panel p-6 rounded-2xl">
                    <div className="mb-4">
                      <span className={`inline-block text-[10px] font-semibold uppercase tracking-widest px-2.5 py-1 rounded-full border mb-3 ${DOMAIN_COLORS[card.domain] || DOMAIN_COLORS.rhythm}`}>
                        {card.domain}
                      </span>
                      <p className="text-slate-200 text-lg leading-relaxed font-medium mb-3">
                        "{card.statement}"
                      </p>
                      {card.detail && (
                        <p className="text-slate-500 text-sm leading-relaxed">{card.detail}</p>
                      )}
                    </div>
                    <div className="p-3 bg-cosmic-500/10 rounded-xl border border-cosmic-500/20">
                      <p className="text-cosmic-400 text-xs font-medium">
                        Planetary basis → <span className="text-slate-300">{card.axis}</span>
                      </p>
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>

            <AnimatePresence>
              {lastFeedback && (
                <motion.div
                  initial={{ opacity: 0, scale: 0.8, y: 10 }}
                  animate={{ opacity: 1, scale: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className={`absolute top-2 z-20 px-4 py-2 rounded-full text-sm font-medium ${
                    lastFeedback.direction === 'right' ? 'bg-green-500/20 text-green-400 border border-green-500/40' :
                    lastFeedback.direction === 'left'  ? 'bg-red-500/20 text-red-400 border border-red-500/40' :
                                                         'bg-yellow-500/20 text-yellow-400 border border-yellow-500/40'
                  }`}
                >
                  {lastFeedback.direction === 'right' ? 'This is me' :
                   lastFeedback.direction === 'left'  ? 'Not me' : 'Partly'}
                  {lastFeedback.trustDelta != null && ` · +${Number(lastFeedback.trustDelta).toFixed(0)} pts`}
                </motion.div>
              )}
            </AnimatePresence>
          </>
        )}
      </div>

      {!isDone && (
        <div className="flex items-center justify-center gap-4 mt-8">
          <button
            onClick={() => handleSwipe('left')}
            disabled={isSubmitting}
            className="w-14 h-14 rounded-full bg-red-500/20 border border-red-500/40 flex items-center justify-center text-red-400 hover:bg-red-500/30 transition-all disabled:opacity-50"
            title="Not me"
          >
            <ArrowLeft size={22} />
          </button>
          <button
            onClick={() => handleSwipe('up')}
            disabled={isSubmitting}
            className="w-12 h-12 rounded-full bg-yellow-500/20 border border-yellow-500/40 flex items-center justify-center text-yellow-400 hover:bg-yellow-500/30 transition-all disabled:opacity-50"
            title="Partly"
          >
            <ArrowUp size={18} />
          </button>
          <button
            onClick={() => handleSwipe('right')}
            disabled={isSubmitting}
            className="w-14 h-14 rounded-full bg-green-500/20 border border-green-500/40 flex items-center justify-center text-green-400 hover:bg-green-500/30 transition-all disabled:opacity-50"
            title="This is me"
          >
            <ArrowRight size={22} />
          </button>
        </div>
      )}

      {!isDone && (
        <div className="flex justify-center mt-4">
          <div className="text-xs text-slate-600">← Not me &nbsp;·&nbsp; ↑ Partly &nbsp;·&nbsp; This is me →</div>
        </div>
      )}
    </div>
  )
}
