import { Link, useLocation } from 'react-router-dom'
import { useStore } from '../store'
import { User, BookOpen, FileText, MessageCircle } from 'lucide-react'

const NAV_ITEMS = [
  { path: '/auth', label: 'My Charts', icon: User, requiresChart: false },
  { path: '/chart', label: 'Chart', icon: BookOpen, requiresChart: true },
  { path: '/reports', label: 'Reports', icon: FileText, requiresChart: true },
  { path: '/chat', label: 'Oracle', icon: MessageCircle, requiresChart: true },
]

// Screens where navigation should be hidden
const HIDDEN_NAV_ROUTES = ['/birth', '/name-analysis']

export default function Nav() {
  const { pathname } = useLocation()
  const { hasChart, userEmail } = useStore()

  // Hide nav on certain screens (like birth entry onboarding)
  if (HIDDEN_NAV_ROUTES.includes(pathname)) {
    return null
  }

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-50 bg-surface-container-low/95 backdrop-blur-xl border-t border-outline-variant/20 rounded-t-3xl shadow-[0_-4px_24px_rgba(29,27,22,0.06)] safe-area-bottom">
      <div className="flex items-center justify-around py-2 pb-safe max-w-lg mx-auto">
        {NAV_ITEMS.map(({ path, label, icon: Icon, requiresChart }) => {
          const isActive = pathname === path
          const isLocked = requiresChart && !hasChart

          return (
            <Link
              key={path}
              to={isLocked ? pathname : path}
              onClick={(e) => isLocked && e.preventDefault()}
              className={`relative flex flex-col items-center gap-1 px-3 py-2 rounded-xl transition-all duration-200 ${
                isActive
                  ? 'bg-primary-container text-on-primary-container scale-105'
                  : isLocked
                  ? 'text-on-surface-variant/40 cursor-not-allowed'
                  : 'text-on-surface-variant hover:text-primary hover:bg-surface-container-high active:scale-95'
              }`}
              aria-current={isActive ? 'page' : undefined}
              aria-disabled={isLocked}
            >
              <Icon size={18} strokeWidth={isActive ? 2.5 : 2} className="transition-transform duration-200" />
              <span className="text-[10px] font-label font-semibold uppercase tracking-wider">{label}</span>
              {/* Email initial badge on My Charts */}
              {path === '/auth' && userEmail && (
                <span className="absolute -top-1 -right-1 w-4 h-4 bg-tertiary text-on-tertiary rounded-full text-[8px] font-bold flex items-center justify-center uppercase">
                  {userEmail[0]}
                </span>
              )}
            </Link>
          )
        })}
      </div>
    </nav>
  )
}
