import { useState, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { useStore } from '../store'
import { ChevronRight, Info, Star, ArrowRight } from 'lucide-react'

const PLANET_COLORS = {
  Sun: '#fbbf24', Moon: '#e2e8f0', Mars: '#ef4444', Mercury: '#34d399',
  Jupiter: '#a78bfa', Venus: '#f472b6', Saturn: '#94a3b8', Rahu: '#6366f1', Ketu: '#fb923c'
}

const PLANET_MEANINGS = {
  Sun: 'Soul, authority, career in leadership, vitality, father figure',
  Moon: 'Mind, emotions, mother, public life, nourishment and home',
  Mars: 'Energy, courage, property, siblings, surgery and accidents',
  Mercury: 'Intellect, communication, business, education, analytics',
  Jupiter: 'Wisdom, wealth, children, teachers, dharma and expansion',
  Venus: 'Relationships, arts, luxury, spouse, beauty and pleasures',
  Saturn: 'Discipline, delays, karma, longevity and hard work',
  Rahu: 'Obsession, technology, foreign elements, sudden gains',
  Ketu: 'Spirituality, past karma, liberation, isolation and detachment'
}

export default function ChartScreen() {
  const navigate = useNavigate()
  const { chartDigest, svg, hasChart, trustScore } = useStore()
  const [selectedPlanet, setSelectedPlanet] = useState(null)
  const [aiNarration, setAiNarration] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const svgRef = useRef(null)

  if (!hasChart || !chartDigest) {
    return (
      <div className="min-h-screen pt-20 pb-24 px-4 flex flex-col items-center justify-center text-center">
        <Star className="text-slate-600 mb-4" size={48} />
        <p className="text-slate-400 mb-4">Your chart hasn't been computed yet.</p>
        <button
          onClick={() => navigate('/birth')}
          className="px-6 py-3 bg-cosmic-600 rounded-xl text-white text-sm font-medium"
        >
          Enter birth details
        </button>
      </div>
    )
  }

  const { lagna, lagna_degree, planets = {}, active_dasha, yogas = [], nakshatra, nakshatra_pada, lagna_nakshatra } = chartDigest
  const moon = planets['Moon'] || {}

  const handlePlanetClick = (planetName) => {
    setSelectedPlanet(planetName)
    const planetData = planets[planetName]
    if (!planetData) return
    const sign = planetData.sign
    const house = Object.entries(chartDigest.houses || {}).find(([_, h]) => h.planets?.includes(planetName))
    const houseNum = house ? house[0] : '?'
    const meaning = PLANET_MEANINGS[planetName] || 'planetary energy'
    setAiNarration(`Your ${planetName} is in ${sign}, placed in the ${houseNum}th house. ${meaning.charAt(0).toUpperCase() + meaning.slice(1)}. This placement suggests ${getPlacementNarrative(planetName, sign, houseNum)}.`)
  }

  const getPlacementNarrative = (planet, sign, house) => {
    const narratives = {
      'Sun': `a strong drive toward authority and recognition — your identity is tied to achievement`,
      'Moon': `emotional sensitivity and deep intuition — your mind is drawn to nurturing and connection`,
      'Mars': `direct, assertive energy — you act quickly and decisively when motivated`,
      'Mercury': `sharp analytical thinking — communication and learning are your natural strengths`,
      'Jupiter': `natural wisdom and generosity — others look to you for guidance`,
      'Venus': `appreciation for beauty and harmony — relationships are central to your experience`,
      'Saturn': `discipline built through challenge — your greatest strengths came through struggle`,
      'Rahu': `an insatiable drive toward the unconventional — you're drawn to what others overlook`,
      'Ketu': `a wisdom that transcends this lifetime — you have unusual depth in spiritual matters`
    }
    return narratives[planet] || `a unique configuration that colors this area of your life`
  }

  return (
    <div className="min-h-screen pt-14 pb-24 px-4 max-w-lg mx-auto">
      <div className="pt-4 pb-2">
        <h1 className="text-lg font-semibold text-slate-200">Your Chart</h1>
        <p className="text-xs text-slate-500">{lagna} Lagna · {nakshatra} {nakshatra_pada ? `Pada ${nakshatra_pada}` : ''} · Tap any planet</p>
      </div>

      <div className="glass-panel p-4 mb-4">
        {svg ? (
          <div
            ref={svgRef}
            dangerouslySetInnerHTML={{ __html: svg }}
            onClick={(e) => {
              const planetEl = e.target.closest('[data-planet]')
              if (planetEl) {
                handlePlanetClick(planetEl.getAttribute('data-planet'))
              }
            }}
            className="w-full aspect-square cursor-pointer rounded-lg overflow-hidden"
          />
        ) : (
          <div className="w-full aspect-square bg-deep-800 rounded-lg flex items-center justify-center">
            <p className="text-slate-500">Chart unavailable</p>
          </div>
        )}

        {active_dasha && (
          <div className="mt-3 space-y-2">
            <div className="p-3 bg-gold-500/10 border border-gold-500/30 rounded-xl">
              <div className="flex items-center gap-2 mb-2">
                <div className="w-2 h-2 rounded-full bg-gold-400 animate-pulse-slow" />
                <span className="text-gold-400 text-xs font-semibold">Mahadasha</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-200 text-sm font-semibold">{active_dasha.maha_dasha}</span>
                <span className="text-slate-400 text-xs">{active_dasha.start?.replace('-', '/')} – {active_dasha.end?.replace('-', '/')}</span>
              </div>
            </div>
            {active_dasha.antar_dasha && (
              <div className="p-3 bg-cosmic-500/10 border border-cosmic-500/30 rounded-xl">
                <div className="flex items-center gap-2 mb-2">
                  <div className="w-2 h-2 rounded-full bg-cosmic-400" />
                  <span className="text-cosmic-400 text-xs font-semibold">Current Antardasha</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-200 text-sm font-semibold">{active_dasha.antar_dasha}</span>
                  <span className="text-slate-400 text-xs">
                    {active_dasha.antar_start?.replace('-', '/')} – {active_dasha.antar_end?.replace('-', '/')}
                  </span>
                </div>
              </div>
            )}
            <div className="p-3 bg-slate-800/40 rounded-xl border border-slate-700/30">
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-500">Moon Nakshatra</span>
                <span className="text-slate-300 font-medium">{moon.nakshatra} Pada {moon.pada} · {moon.sign} {moon.degree?.toFixed(1)}°</span>
              </div>
              <div className="flex items-center justify-between text-xs mt-1">
                <span className="text-slate-500">Lagna</span>
                <span className="text-slate-300 font-medium">{lagna} {lagna_degree?.toFixed(1)}° · {lagna_nakshatra}</span>
              </div>
            </div>
          </div>
        )}
      </div>

      <AnimatePresence>
        {selectedPlanet && (
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -16 }}
            className="glass-panel p-5 mb-4"
          >
            <div className="flex items-center gap-3 mb-3">
              <div
                className="w-10 h-10 rounded-full flex items-center justify-center text-deep-900 font-bold text-sm"
                style={{ backgroundColor: PLANET_COLORS[selectedPlanet] || '#64748b' }}
              >
                {selectedPlanet.slice(0, 2)}
              </div>
              <div>
                <div className="font-semibold text-slate-200">{selectedPlanet}</div>
                <div className="text-xs text-slate-400">{planets[selectedPlanet]?.sign} · {planets[selectedPlanet]?.nakshatra}</div>
              </div>
            </div>
            <p className="text-slate-300 text-sm leading-relaxed">{aiNarration}</p>
            <p className="text-slate-500 text-xs mt-2">Degree: {planets[selectedPlanet]?.degree?.toFixed(1)}° · Pada: {planets[selectedPlanet]?.pada}</p>
          </motion.div>
        )}
      </AnimatePresence>

      {yogas.length > 0 && (
        <div className="glass-panel p-4 mb-4">
          <h3 className="text-sm font-semibold text-slate-300 mb-3 flex items-center gap-2">
            <Star size={14} className="text-gold-400" />
            Active Yogas
          </h3>
          <div className="space-y-2">
            {yogas.map((yoga, i) => (
              <div key={i} className="flex items-center justify-between py-2 border-b border-slate-700/40 last:border-0">
                <div>
                  <span className="text-slate-200 text-sm font-medium">{yoga.name}</span>
                  <span className={`ml-2 text-xs px-2 py-0.5 rounded-full ${yoga.strength === 'strong' ? 'bg-green-500/20 text-green-400' : 'bg-yellow-500/20 text-yellow-400'}`}>
                    {yoga.strength}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <button
        onClick={() => navigate('/river')}
        className="w-full py-3 rounded-xl bg-slate-700/50 hover:bg-slate-700 text-slate-200 font-medium text-sm transition-all flex items-center justify-center gap-2"
      >
        Explore your Life River <ArrowRight size={16} />
      </button>
    </div>
  )
}
