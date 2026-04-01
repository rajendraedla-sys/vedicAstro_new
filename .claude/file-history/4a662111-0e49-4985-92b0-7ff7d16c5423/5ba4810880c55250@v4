import { useState } from 'react'
import { t as translate, PLANET_CHART_ABBREV } from '../lib/translations'

const SIGNS = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
               'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']

const SIGN_SYMBOLS = {
  Aries: '\u2648', Taurus: '\u2649', Gemini: '\u264A', Cancer: '\u264B',
  Leo: '\u264C', Virgo: '\u264D', Libra: '\u264E', Scorpio: '\u264F',
  Sagittarius: '\u2650', Capricorn: '\u2651', Aquarius: '\u2652', Pisces: '\u2653'
}

const PLANET_ABBREV = {
  Sun: 'Su', Moon: 'Mo', Mars: 'Ma', Mercury: 'Me',
  Jupiter: 'Ju', Venus: 'Ve', Saturn: 'Sa', Rahu: 'Ra', Ketu: 'Ke', Lagna: 'As'
}

const PLANET_COLORS = {
  Sun: '#B8860B', Moon: '#78716c', Mars: '#8C250A', Mercury: '#2E7D32',
  Jupiter: '#6B21A8', Venus: '#C2185B', Saturn: '#455A64', Rahu: '#1A237E',
  Ketu: '#E65100', Lagna: '#0097A7'
}

// South Indian chart house positions (fixed signs)
const SOUTH_INDIAN_LAYOUT = [
  // Row 0: top row
  { row: 0, col: 0, sign: 'Pisces' },
  { row: 0, col: 1, sign: 'Aries' },
  { row: 0, col: 2, sign: 'Taurus' },
  { row: 0, col: 3, sign: 'Gemini' },
  // Row 1
  { row: 1, col: 0, sign: 'Aquarius' },
  { row: 1, col: 3, sign: 'Cancer' },
  // Row 2
  { row: 2, col: 0, sign: 'Capricorn' },
  { row: 2, col: 3, sign: 'Leo' },
  // Row 3: bottom row
  { row: 3, col: 0, sign: 'Sagittarius' },
  { row: 3, col: 1, sign: 'Scorpio' },
  { row: 3, col: 2, sign: 'Libra' },
  { row: 3, col: 3, sign: 'Virgo' },
]

export default function ChartVisualization({ chartDigest, onPlanetClick, chartType = 'D1', lang = 'en' }) {
  const [hoveredHouse, setHoveredHouse] = useState(null)

  if (!chartDigest || !chartDigest.planets) {
    return (
      <div className="w-full aspect-square bg-surface-container rounded-lg flex items-center justify-center">
        <p className="text-on-surface-variant font-body">No chart data</p>
      </div>
    )
  }

  const { planets, houses, lagna } = chartDigest
  const navamsa = chartDigest.navamsa?.positions || {}

  // Build planet map based on chart type
  const signPlanets = {}
  SIGNS.forEach(sign => { signPlanets[sign] = [] })

  if (chartType === 'D9') {
    // Navamsa: use D9 sign for each planet
    Object.entries(navamsa).forEach(([name, d9data]) => {
      if (d9data && d9data.d9_sign && name !== 'Lagna') {
        signPlanets[d9data.d9_sign].push({
          name,
          sign: d9data.d9_sign,
          isVargottama: d9data.is_vargottama,
          isPushkara: d9data.is_pushkara,
          d9_dignity: d9data.d9_dignity,
        })
      }
    })
    // Fallback: if no navamsa data, show message
    if (Object.values(signPlanets).every(arr => arr.length === 0)) {
      Object.entries(planets).forEach(([name, data]) => {
        if (data && data.sign && name !== 'Lagna') {
          signPlanets[data.sign].push({ name, ...data })
        }
      })
    }
  } else if (chartType === 'D10') {
    // Dashamsa: compute D10 from longitude
    Object.entries(planets).forEach(([name, data]) => {
      if (!data || name === 'Lagna' || !data.longitude) {
        if (data && data.sign && name !== 'Lagna') signPlanets[data.sign].push({ name, ...data })
        return
      }
      const lon = data.longitude % 360
      const signIdx = Math.floor(lon / 30)
      const degInSign = lon % 30
      const d10Num = Math.floor(degInSign / 3)
      let d10SignIdx
      if (signIdx % 2 === 0) { // Odd signs
        d10SignIdx = (signIdx + d10Num) % 12
      } else { // Even signs
        d10SignIdx = (signIdx + d10Num + 9) % 12
      }
      const d10Sign = SIGNS[d10SignIdx]
      signPlanets[d10Sign].push({ name, sign: d10Sign, d10: true })
    })
  } else {
    // D1 Rasi: standard
    Object.entries(planets).forEach(([name, data]) => {
      if (data && data.sign && name !== 'Lagna') {
        signPlanets[data.sign].push({ name, ...data })
      }
    })
  }

  // Compute lagna for each chart type
  let lagnaSign = lagna || chartDigest.lagna
  if (chartType === 'D9') {
    // D9 lagna = navamsa sign of the D1 lagna degree
    const lagnaData = planets.Lagna || {}
    const lagnaLong = lagnaData.longitude || lagnaData.degree || 0
    if (lagnaLong > 0) {
      const degInSign = lagnaLong % 30
      const signIdx = Math.floor(lagnaLong / 30)
      const navamsaNum = Math.floor(degInSign / (30/9))
      // Navamsa cycle: Fire signs start from Aries, Earth from Cap, Air from Libra, Water from Cancer
      const element = signIdx % 4 // 0=fire, 1=earth, 2=air, 3=water
      const startSign = [0, 9, 6, 3][element] // Aries, Cap, Libra, Cancer
      const d9Idx = (startSign + navamsaNum) % 12
      lagnaSign = SIGNS[d9Idx]
    } else if (navamsa) {
      // Try to get from navamsa positions
      const lagnaNav = navamsa.Lagna || navamsa.lagna
      if (lagnaNav?.d9_sign) lagnaSign = lagnaNav.d9_sign
    }
  } else if (chartType === 'D10') {
    // D10 lagna = dashamsa sign of the D1 lagna degree
    const lagnaData = planets.Lagna || {}
    const lagnaLong = lagnaData.longitude || lagnaData.degree || 0
    if (lagnaLong > 0) {
      const signIdx = Math.floor(lagnaLong / 30)
      const degInSign = lagnaLong % 30
      const d10Num = Math.floor(degInSign / 3)
      let d10Idx
      if (signIdx % 2 === 0) { // Odd signs
        d10Idx = (signIdx + d10Num) % 12
      } else { // Even signs
        d10Idx = (signIdx + d10Num + 9) % 12
      }
      lagnaSign = SIGNS[d10Idx]
    }
  }

  const renderHouse = (sign, row, col) => {
    const planetsInSign = signPlanets[sign] || []
    const isLagna = sign === lagnaSign
    const isHovered = hoveredHouse === sign

    // Calculate house number from lagna
    const lagnaIndex = SIGNS.indexOf(lagnaSign)
    const signIndex = SIGNS.indexOf(sign)
    const houseNum = ((signIndex - lagnaIndex + 12) % 12) + 1

    return (
      <div
        key={sign}
        className={`
          relative border border-outline-variant/50 p-1
          ${isLagna ? 'bg-primary-container/30 border-primary/50' : 'bg-surface-container/50'}
          ${isHovered ? 'bg-surface-container-high/50' : ''}
          transition-colors cursor-pointer
        `}
        style={{
          gridRow: row + 1,
          gridColumn: col + 1,
        }}
        onMouseEnter={() => setHoveredHouse(sign)}
        onMouseLeave={() => setHoveredHouse(null)}
      >
        {/* Sign symbol and house number */}
        <div className="absolute top-0.5 left-1 text-[10px] text-on-surface-variant flex items-center gap-1 font-label">
          <span>{SIGN_SYMBOLS[sign]}</span>
          <span className="text-outline-variant">{houseNum}</span>
        </div>

        {/* Lagna marker */}
        {isLagna && (
          <div className="absolute top-0.5 right-1 text-[10px] text-primary font-label font-bold">
            {PLANET_CHART_ABBREV.Lagna?.[lang] || 'As'}
          </div>
        )}

        {/* Planets */}
        <div className="flex flex-wrap gap-0.5 justify-center items-center h-full pt-3">
          {planetsInSign.map((planet) => (
            <button
              key={planet.name}
              onClick={() => onPlanetClick && onPlanetClick(planet.name)}
              className="px-1 py-0.5 rounded text-[11px] font-label font-semibold hover:scale-110 transition-transform"
              style={{
                backgroundColor: PLANET_COLORS[planet.name] + '22',
                color: PLANET_COLORS[planet.name],
                border: `1px solid ${PLANET_COLORS[planet.name]}40`
              }}
              title={`${translate('planet', planet.name, lang)} (${planet.name}) - ${planet.degree?.toFixed(1) || ''}° ${planet.nakshatra || ''}`}
            >
              {PLANET_CHART_ABBREV[planet.name]?.[lang] || PLANET_ABBREV[planet.name] || planet.name.slice(0, 2)}
              {planet.is_retrograde && <span className="text-[8px] ml-0.5">R</span>}
              {planet.isVargottama && <span className="text-[8px] ml-0.5 text-tertiary">V</span>}
              {planet.isPushkara && <span className="text-[8px] ml-0.5 text-secondary">P</span>}
            </button>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="w-full aspect-square bg-surface-container-low rounded-lg p-2 shadow-card">
      <div
        className="w-full h-full grid gap-0.5"
        style={{
          gridTemplateColumns: 'repeat(4, 1fr)',
          gridTemplateRows: 'repeat(4, 1fr)'
        }}
      >
        {/* Render the 12 houses in South Indian format */}
        {SOUTH_INDIAN_LAYOUT.map(({ row, col, sign }) => renderHouse(sign, row, col))}

        {/* Center area - chart info */}
        <div
          className="bg-surface-container/80 border border-outline-variant/50 rounded flex flex-col items-center justify-center p-2"
          style={{ gridRow: '2 / 4', gridColumn: '2 / 4' }}
        >
          <div className="text-on-surface-variant text-[10px] uppercase tracking-wider mb-1 font-label">
            {chartType === 'D9' ? 'Navamsa (D9)' : chartType === 'D10' ? 'Dashamsa (D10)' : 'Rasi Chart'}
          </div>
          <div className="text-on-surface text-sm font-headline font-semibold">
            {lang !== 'en' ? translate('rasi', lagnaSign, lang) : lagnaSign}
          </div>
          {lang !== 'en' && <div className="text-on-surface-variant text-[9px] font-label">{lagnaSign}</div>}
          <div className="text-on-surface-variant text-[10px] font-label">Lagna</div>
          {chartDigest.nakshatra && (
            <div className="text-primary text-[10px] mt-1 font-label">
              {chartDigest.nakshatra}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
