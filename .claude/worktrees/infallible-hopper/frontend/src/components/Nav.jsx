import { Link, useLocation } from 'react-router-dom'
import { useStore } from '../store'
import { Star, Activity, GitBranch, Layers, MessageCircle } from 'lucide-react'

const NAV_ITEMS = [
  { path: '/birth', label: 'Birth', icon: Star },
  { path: '/chart', label: 'Chart', icon: Activity },
  { path: '/river', label: 'River', icon: GitBranch },
  { path: '/patterns', label: 'Patterns', icon: Layers },
  { path: '/oracle', label: 'Oracle', icon: MessageCircle },
]

export default function Nav() {
  const { pathname } = useLocation()
  const { hasChart } = useStore()

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-50 bg-deep-800/90 backdrop-blur-lg border-t border-slate-700/50">
      <div className="flex items-center justify-around py-2 max-w-lg mx-auto">
        {NAV_ITEMS.map(({ path, label, icon: Icon }) => {
          const isActive = pathname === path
          const isLocked = path !== '/birth' && !hasChart
          return (
            <Link
              key={path}
              to={isLocked ? '/birth' : path}
              className={`flex flex-col items-center gap-1 px-3 py-2 rounded-xl transition-all duration-200 ${
                isActive
                  ? 'text-cosmic-400 bg-cosmic-500/20'
                  : isLocked
                  ? 'text-slate-600 cursor-not-allowed'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/30'
              }`}
            >
              <Icon size={18} className={isActive ? 'text-cosmic-400' : ''} />
              <span className="text-[10px] font-medium tracking-wide">{label}</span>
            </Link>
          )
        })}
      </div>
    </nav>
  )
}
