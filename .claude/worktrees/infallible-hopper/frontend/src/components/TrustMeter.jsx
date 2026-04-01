import { useEffect, useRef } from 'react'

export default function TrustMeter({ score = 0 }) {
  const arcRef = useRef(null)
  const clampedScore = Math.min(Math.max(score, 0), 100)

  const radius = 16
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (clampedScore / 100) * circumference

  const getColor = (s) => {
    if (s < 30) return '#64748b'
    if (s < 50) return '#f59e0b'
    if (s < 75) return '#6366f1'
    return '#22d3ee'
  }

  const getLabel = (s) => {
    if (s < 20) return 'Observing'
    if (s < 40) return 'Building'
    if (s < 60) return 'Trusting'
    if (s < 80) return 'Calibrated'
    return 'Oracle Ready'
  }

  const color = getColor(clampedScore)

  return (
    <div className="fixed top-0 left-0 right-0 z-50 flex items-center justify-between px-4 py-2 bg-deep-900/90 backdrop-blur-lg border-b border-slate-800/50">
      <div className="flex items-center gap-2">
        <div className="text-gold-400 font-semibold text-sm tracking-wider">JyotishAI</div>
      </div>

      <div className="flex items-center gap-3">
        <span className="text-slate-400 text-xs">{getLabel(clampedScore)}</span>
        <div className="relative w-9 h-9 flex items-center justify-center">
          <svg width="36" height="36" viewBox="0 0 36 36" className="rotate-[-90deg]">
            <circle
              cx="18" cy="18" r={radius}
              fill="none"
              stroke="#1e293b"
              strokeWidth="3"
            />
            <circle
              ref={arcRef}
              cx="18" cy="18" r={radius}
              fill="none"
              stroke={color}
              strokeWidth="3"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              className="trust-arc-fill"
              style={{ filter: clampedScore > 60 ? `drop-shadow(0 0 4px ${color})` : 'none' }}
            />
          </svg>
          <span className="absolute text-[9px] font-bold" style={{ color }}>
            {Math.round(clampedScore)}
          </span>
        </div>
      </div>
    </div>
  )
}
