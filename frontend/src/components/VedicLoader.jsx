/**
 * VedicLoader — Mandala/Kalachakra-inspired loading spinner
 * Replaces plain Loader2 spinner with sacred geometry animation
 */
export default function VedicLoader({ text = 'Analyzing your cosmic blueprint...', size = 'md' }) {
  const dims = size === 'sm' ? 40 : size === 'lg' ? 80 : 60

  return (
    <div className="flex flex-col items-center gap-3">
      <div className="relative" style={{ width: dims, height: dims }}>
        {/* Outer ring — 12 rasi segments rotating */}
        <svg viewBox="0 0 100 100" className="w-full h-full animate-spin-slow">
          <circle cx="50" cy="50" r="45" fill="none" stroke="currentColor" strokeWidth="0.5" className="text-outline-variant/30" />
          {Array.from({ length: 12 }, (_, i) => {
            const angle = (i * 30 - 90) * Math.PI / 180
            const x1 = 50 + 38 * Math.cos(angle)
            const y1 = 50 + 38 * Math.sin(angle)
            const x2 = 50 + 45 * Math.cos(angle)
            const y2 = 50 + 45 * Math.sin(angle)
            return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke="currentColor" strokeWidth="1.5"
              className={i % 3 === 0 ? 'text-primary' : 'text-outline-variant/40'} />
          })}
          {/* Kalachakra-style inner triangle */}
          <polygon points="50,20 25,65 75,65" fill="none" stroke="currentColor" strokeWidth="0.8" className="text-secondary/40" />
          <polygon points="50,80 25,35 75,35" fill="none" stroke="currentColor" strokeWidth="0.8" className="text-secondary/40" />
        </svg>

        {/* Inner pulsing circle */}
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="w-3 h-3 rounded-full bg-primary animate-pulse" />
        </div>
      </div>

      {text && (
        <p className="text-xs text-on-surface-variant font-body text-center animate-pulse">
          {text}
        </p>
      )}
    </div>
  )
}
