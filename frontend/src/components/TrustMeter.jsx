import { useRef } from 'react'
import { useLocation, Link } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'

// Screens where the header should be hidden
const HIDDEN_HEADER_ROUTES = ['/birth']

// Screens with back navigation
const BACK_NAV_ROUTES = {
  '/feedback': '/home',
}

export default function TrustMeter({ score = 0 }) {
  const { pathname } = useLocation()
  const arcRef = useRef(null)
  const clampedScore = Math.min(Math.max(score, 0), 100)

  // Hide header on certain screens (like birth entry onboarding)
  if (HIDDEN_HEADER_ROUTES.includes(pathname)) {
    return null
  }

  const radius = 16
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (clampedScore / 100) * circumference

  const getColor = (s) => {
    if (s < 30) return '#8b716b'     // outline
    if (s < 50) return '#7e5700'     // secondary
    if (s < 75) return '#8c250a'     // primary-container
    return '#003d0c'                 // tertiary (positive)
  }

  const getLabel = (s) => {
    if (s < 20) return 'Observing'
    if (s < 40) return 'Building'
    if (s < 60) return 'Trusting'
    if (s < 80) return 'Calibrated'
    return 'Oracle Ready'
  }

  const color = getColor(clampedScore)
  const backRoute = BACK_NAV_ROUTES[pathname]

  return (
    <header className="fixed top-0 left-0 right-0 z-50 bg-surface-container-low/95 backdrop-blur-xl border-b border-outline-variant/10 safe-area-top">
      <div className="flex items-center justify-between px-4 py-3 pt-safe max-w-screen-2xl mx-auto">
        <div className="flex items-center gap-2">
          {backRoute ? (
            <Link
              to={backRoute}
              className="flex items-center gap-2 text-on-surface-variant hover:text-primary transition-colors"
              aria-label="Go back"
            >
              <ArrowLeft size={20} />
              <span className="text-primary font-headline text-xl italic tracking-tight">JyotishAI</span>
            </Link>
          ) : (
            <span className="text-primary font-headline text-xl italic tracking-tight">JyotishAI</span>
          )}
        </div>

        <div className="flex items-center gap-3">
          <span className="text-on-surface-variant text-xs font-label font-medium uppercase tracking-wider">
            {getLabel(clampedScore)}
          </span>
          <div className="relative w-9 h-9 flex items-center justify-center">
            <svg width="36" height="36" viewBox="0 0 36 36" className="rotate-[-90deg]">
              <circle
                cx="18" cy="18" r={radius}
                fill="none"
                stroke="#e7e2d9"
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
              />
            </svg>
            <span className="absolute text-[9px] font-label font-bold" style={{ color }}>
              {Math.round(clampedScore)}
            </span>
          </div>
        </div>
      </div>
    </header>
  )
}
