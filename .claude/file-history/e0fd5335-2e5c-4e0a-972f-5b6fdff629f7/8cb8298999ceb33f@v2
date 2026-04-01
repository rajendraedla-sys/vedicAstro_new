/**
 * VedicTheme — Sacred geometry overlays and Ganesha watermark
 * Used as background/overlay in chart and report screens
 */

// Ganesha Om SVG watermark (very subtle)
export function GaneshaWatermark({ opacity = 0.03 }) {
  return (
    <div className="absolute inset-0 pointer-events-none overflow-hidden" style={{ opacity }}>
      <svg viewBox="0 0 200 200" className="w-full h-full" fill="currentColor">
        {/* Simplified Om symbol */}
        <text x="100" y="120" textAnchor="middle" fontSize="120" fontFamily="serif" className="text-primary">
          ॐ
        </text>
      </svg>
    </div>
  )
}

// Kalachakra-inspired corner decorations
export function SacredCorners() {
  const corner = (
    <svg viewBox="0 0 30 30" className="w-6 h-6 text-secondary/20">
      <path d="M0 0 L30 0 L30 5 L5 5 L5 30 L0 30 Z" fill="currentColor" />
      <circle cx="15" cy="15" r="3" fill="none" stroke="currentColor" strokeWidth="0.5" />
    </svg>
  )

  return (
    <>
      <div className="absolute top-0 left-0">{corner}</div>
      <div className="absolute top-0 right-0 rotate-90">{corner}</div>
      <div className="absolute bottom-0 right-0 rotate-180">{corner}</div>
      <div className="absolute bottom-0 left-0 -rotate-90">{corner}</div>
    </>
  )
}

// Small Om icon for headers
export function OmIcon({ size = 14, className = '' }) {
  return (
    <span className={`inline-block font-serif ${className}`} style={{ fontSize: size, lineHeight: 1 }}>
      ॐ
    </span>
  )
}

// Vedic section divider
export function VedicDivider() {
  return (
    <div className="flex items-center gap-2 my-3">
      <div className="flex-1 h-px bg-gradient-to-r from-transparent via-outline-variant/30 to-transparent" />
      <OmIcon size={10} className="text-outline-variant/30" />
      <div className="flex-1 h-px bg-gradient-to-r from-transparent via-outline-variant/30 to-transparent" />
    </div>
  )
}
