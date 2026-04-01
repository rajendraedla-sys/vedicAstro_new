import { useEffect, useRef, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { useStore } from '../store'
import { addTimelineEvent } from '../lib/api'
import { Plus, ArrowRight, CheckCircle } from 'lucide-react'

const EVENT_TYPES = [
  { id: 'marriage', label: 'Marriage', color: '#f472b6' },
  { id: 'career_change', label: 'Career Change', color: '#60a5fa' },
  { id: 'relocation', label: 'Relocation', color: '#34d399' },
  { id: 'health', label: 'Health Episode', color: '#ef4444' },
  { id: 'child_birth', label: 'Child Born', color: '#fbbf24' },
  { id: 'property', label: 'Property', color: '#a78bfa' },
  { id: 'loss', label: 'Loss / Grief', color: '#94a3b8' },
]

const DASHA_COLORS = ['#6366f1', '#f59e0b', '#34d399', '#ef4444', '#a78bfa', '#f472b6', '#60a5fa', '#fb923c', '#22d3ee']

export default function LifeRiver() {
  const navigate = useNavigate()
  const { sessionId, chartDigest, hasChart, setTrustScore, incrementEvents, trustScore } = useStore()
  const svgRef = useRef(null)
  const [events, setEvents] = useState([])
  const [adding, setAdding] = useState(false)
  const [selectedType, setSelectedType] = useState('career_change')
  const [selectedYear, setSelectedYear] = useState(new Date().getFullYear() - 5)
  const [validation, setValidation] = useState(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  if (!hasChart || !chartDigest) {
    return (
      <div className="min-h-screen pt-20 pb-24 px-4 flex flex-col items-center justify-center text-center">
        <p className="text-slate-400 mb-4">Complete your birth chart first.</p>
        <button onClick={() => navigate('/birth')} className="px-6 py-3 bg-cosmic-600 rounded-xl text-white text-sm font-medium">Enter birth details</button>
      </div>
    )
  }

  const birthYear = chartDigest.birth_data?.dob ? parseInt(chartDigest.birth_data.dob.split('-')[0]) : 1985
  const currentYear = new Date().getFullYear()
  const years = Array.from({ length: currentYear - birthYear + 5 }, (_, i) => birthYear + i)

  const dashas = [
    { lord: chartDigest.active_dasha?.maha_dasha || 'Saturn', startYear: 2007, endYear: 2026, color: DASHA_COLORS[0] },
    { lord: chartDigest.active_dasha?.antar_dasha || 'Mercury', startYear: 2026, endYear: 2043, color: DASHA_COLORS[1] },
  ]

  const handleAddEvent = async () => {
    setIsSubmitting(true)
    try {
      const result = await addTimelineEvent({
        session_id: sessionId,
        event_type: selectedType,
        year: selectedYear
      })
      const newEvent = { type: selectedType, year: selectedYear, validation: result.validation_result, dasha: result.dasha_period }
      setEvents(prev => [...prev, newEvent])
      setValidation(result)
      setTrustScore(result.trust_score || trustScore)
      incrementEvents()
      setAdding(false)
      setTimeout(() => setValidation(null), 4000)
    } catch (err) {
      console.error(err)
    } finally {
      setIsSubmitting(false)
    }
  }

  const W = 600
  const H = 120
  const leftPad = 20
  const rightPad = 20
  const chartWidth = W - leftPad - rightPad
  const yearToX = (y) => leftPad + ((y - (birthYear - 1)) / (currentYear + 5 - (birthYear - 1))) * chartWidth

  return (
    <div className="min-h-screen pt-14 pb-24 px-4 max-w-lg mx-auto">
      <div className="pt-4 pb-2">
        <h1 className="text-lg font-semibold text-slate-200">Life River</h1>
        <p className="text-xs text-slate-500">Your life mapped on dasha periods — drop events to validate</p>
      </div>

      <div className="glass-panel p-4 mb-4 overflow-x-auto">
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} className="min-w-full">
          {dashas.map((d, i) => {
            const x1 = Math.max(yearToX(d.startYear), leftPad)
            const x2 = Math.min(yearToX(d.endYear), W - rightPad)
            return (
              <g key={i}>
                <rect
                  x={x1} y={20} width={Math.max(x2 - x1, 0)} height={60}
                  fill={d.color} opacity={0.15} rx={4}
                  className="dasha-band"
                />
                <rect x={x1} y={20} width={2} height={60} fill={d.color} opacity={0.6} />
                <text x={x1 + 6} y={36} fontSize={9} fill={d.color} fontFamily="monospace" fontWeight="600">{d.lord}</text>
              </g>
            )
          })}

          <line x1={leftPad} y1={50} x2={W - rightPad} y2={50} stroke="#334155" strokeWidth={1.5} />

          {years.filter(y => y % 5 === 0).map(y => (
            <g key={y}>
              <line x1={yearToX(y)} y1={44} x2={yearToX(y)} y2={56} stroke="#475569" strokeWidth={1} />
              <text x={yearToX(y)} y={86} fontSize={8} fill="#64748b" textAnchor="middle" fontFamily="monospace">{y}</text>
            </g>
          ))}

          {events.map((ev, i) => {
            const evType = EVENT_TYPES.find(e => e.id === ev.type)
            const x = yearToX(ev.year)
            return (
              <g key={i}>
                <circle cx={x} cy={50} r={7} fill={evType?.color || '#64748b'} opacity={0.9} />
                <text x={x} y={28} fontSize={8} fill={evType?.color || '#64748b'} textAnchor="middle" fontFamily="monospace">{ev.year}</text>
              </g>
            )
          })}

          <rect x={yearToX(currentYear) - 1} y={18} width={2} height={64} fill="#fbbf24" opacity={0.8} />
          <text x={yearToX(currentYear)} y={12} fontSize={8} fill="#fbbf24" textAnchor="middle" fontFamily="monospace">NOW</text>
        </svg>

        <div className="flex flex-wrap gap-2 mt-3">
          {dashas.map((d, i) => (
            <div key={i} className="flex items-center gap-1.5">
              <div className="w-2.5 h-2.5 rounded-sm" style={{ backgroundColor: d.color }} />
              <span className="text-slate-400 text-xs">{d.lord} ({d.startYear}–{d.endYear})</span>
            </div>
          ))}
        </div>
      </div>

      <AnimatePresence>
        {validation && (
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="glass-panel p-4 mb-4 border border-cosmic-500/30"
          >
            <div className="flex items-start gap-3">
              <CheckCircle className="text-green-400 flex-shrink-0 mt-0.5" size={16} />
              <div>
                <p className="text-slate-200 text-sm font-medium">{validation.dasha_period}</p>
                <p className="text-slate-400 text-xs mt-1">{validation.validation_result?.explanation}</p>
                <p className="text-cosmic-400 text-xs mt-1">+{validation.trust_delta?.toFixed(0)} trust points</p>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {adding && (
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -16 }}
            className="glass-panel p-5 mb-4"
          >
            <p className="text-slate-300 text-sm font-medium mb-3">What happened?</p>
            <div className="grid grid-cols-2 gap-2 mb-4">
              {EVENT_TYPES.map(({ id, label, color }) => (
                <button
                  key={id}
                  onClick={() => setSelectedType(id)}
                  className={`flex items-center gap-2 py-2.5 px-3 rounded-xl border text-sm transition-all ${
                    selectedType === id
                      ? 'border-cosmic-500/70 bg-cosmic-500/20 text-cosmic-300'
                      : 'border-slate-600/40 text-slate-400 hover:border-slate-500/60'
                  }`}
                >
                  <div className="w-2.5 h-2.5 rounded-full flex-shrink-0" style={{ backgroundColor: color }} />
                  {label}
                </button>
              ))}
            </div>

            <p className="text-slate-400 text-xs mb-2">Year</p>
            <input
              type="range"
              min={birthYear}
              max={currentYear}
              value={selectedYear}
              onChange={(e) => setSelectedYear(parseInt(e.target.value))}
              className="w-full mb-1 accent-cosmic-500"
            />
            <div className="flex justify-between text-xs text-slate-500 mb-4">
              <span>{birthYear}</span>
              <span className="text-gold-400 font-medium">{selectedYear}</span>
              <span>{currentYear}</span>
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setAdding(false)}
                className="flex-1 py-2.5 rounded-xl border border-slate-600/40 text-slate-400 text-sm hover:border-slate-500/70 transition-all"
              >
                Cancel
              </button>
              <button
                onClick={handleAddEvent}
                disabled={isSubmitting}
                className="flex-1 py-2.5 rounded-xl bg-cosmic-600 hover:bg-cosmic-500 text-white text-sm font-medium transition-all disabled:opacity-60"
              >
                {isSubmitting ? 'Pinning...' : 'Pin this event'}
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {!adding && (
        <button
          onClick={() => setAdding(true)}
          className="w-full py-3 rounded-xl border border-dashed border-slate-600/50 text-slate-400 hover:border-cosmic-500/50 hover:text-cosmic-400 text-sm flex items-center justify-center gap-2 transition-all mb-3"
        >
          <Plus size={16} /> Drop a life event
        </button>
      )}

      <button
        onClick={() => navigate('/patterns')}
        className="w-full py-3 rounded-xl bg-slate-700/50 hover:bg-slate-700 text-slate-200 font-medium text-sm transition-all flex items-center justify-center gap-2"
      >
        Explore Patterns <ArrowRight size={16} />
      </button>
    </div>
  )
}
