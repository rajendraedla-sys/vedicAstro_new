import { useState, useEffect, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useStore } from '../store'
import { computeChart } from '../lib/api'
import axios from 'axios'
import { Hospital, FileText, Heart, Loader2, CheckCircle, ChevronRight, MapPin, Clock, Calendar, Globe, Search } from 'lucide-react'

const MONTHS = [
  { val: '01', label: 'January' }, { val: '02', label: 'February' },
  { val: '03', label: 'March' }, { val: '04', label: 'April' },
  { val: '05', label: 'May' }, { val: '06', label: 'June' },
  { val: '07', label: 'July' }, { val: '08', label: 'August' },
  { val: '09', label: 'September' }, { val: '10', label: 'October' },
  { val: '11', label: 'November' }, { val: '12', label: 'December' }
]

const COUNTRIES = [
  'India', 'USA', 'UK', 'UAE', 'Canada', 'Australia', 'Singapore',
  'Malaysia', 'Sri Lanka', 'Nepal', 'Pakistan', 'Bangladesh', 'Germany',
  'France', 'New Zealand', 'South Africa', 'Other'
]

const AYANAMSHA_OPTIONS = [
  {
    id: 'Lahiri',
    label: 'Lahiri (Chitrapaksha)',
    subtitle: 'Official Indian Govt standard · Most popular',
    detail: 'Used by Jagannatha Hora, Parashara Light, and most Indian software. 23.86° at J2000.',
    recommended: true
  },
  {
    id: 'Raman',
    label: 'BV Raman',
    subtitle: 'Raman tradition · 1.45° less than Lahiri',
    detail: 'Used by followers of BV Raman. Can shift the lagna by 1–2° vs Lahiri. 22.41° at J2000.',
    recommended: false
  },
  {
    id: 'KP',
    label: 'KP (Krishnamurti Paddhati)',
    subtitle: 'KP system · Nearly identical to Lahiri',
    detail: 'Only 0.097° difference from Lahiri. Use if you follow KP system specifically. 23.76° at J2000.',
    recommended: false
  }
]

const RELIABILITY_OPTIONS = [
  { id: 'hospital_record', label: 'Hospital record', subtitle: '95% reliability', icon: Hospital },
  { id: 'birth_certificate', label: 'Birth certificate', subtitle: '80% reliability', icon: FileText },
  { id: 'mothers_memory', label: "Mother's memory", subtitle: '55% reliability', icon: Heart }
]

const STEPS = ['date', 'time', 'place', 'ayanamsha', 'reliability', 'confirm']

export default function BirthEntry() {
  const navigate = useNavigate()
  const { sessionId, setChart, setBirthData, setTrustScore, setCurrentScreen, birthData: existingBD, resetSession } = useStore()

  // Pre-fill from existing birth data (when user clicks "Edit" from ChartScreen)
  const prefill = existingBD || {}
  const prefillDob = prefill.dob ? prefill.dob.split('-') : []
  const prefillTob = (prefill.tob_original || prefill.tob || '').split(':')
  const prefillHour24 = parseInt(prefillTob[0]) || 0
  const prefillHour12 = prefillHour24 === 0 ? 12 : prefillHour24 > 12 ? prefillHour24 - 12 : prefillHour24
  const prefillAmpm = prefillHour24 >= 12 ? 'PM' : 'AM'

  const [step, setStep] = useState('date')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [name, setName] = useState(prefill.name || '')
  const [gender, setGender] = useState(prefill.gender || '')

  // Date fields
  const [day, setDay] = useState(prefillDob[2] || '')
  const [month, setMonth] = useState(prefillDob[1] || '')
  const [year, setYear] = useState(prefillDob[0] || '')

  // Time fields
  const [hour, setHour] = useState(prefillHour12 ? String(prefillHour12) : '')
  const [minute, setMinute] = useState(prefillTob[1] || '')
  const [ampm, setAmpm] = useState(prefillAmpm)
  const [unknownTime, setUnknownTime] = useState(false)

  // Place fields — pre-fill from existing data
  const prefillPob = typeof prefill.pob === 'string' ? prefill.pob : (prefill.pob?.name || prefill.pob?.display || '')
  const [city, setCity] = useState(prefillPob.split(',')[0] || '')
  const [country, setCountry] = useState('India')
  const [placeQuery, setPlaceQuery] = useState(prefillPob)
  const [placeSuggestions, setPlaceSuggestions] = useState([])
  const [selectedPlace, setSelectedPlace] = useState(
    typeof prefill.pob === 'object' && prefill.pob?.latitude ? prefill.pob : null
  )
  const [searchingPlace, setSearchingPlace] = useState(false)
  const searchTimer = useRef(null)

  // Preferences
  const [ayanamsha, setAyanamsha] = useState(prefill.ayanamsha || 'Lahiri')
  const [reliability, setReliability] = useState('birth_certificate')

  const stepIndex = STEPS.indexOf(step)

  const getDob = () => {
    const y = year.trim()
    const m = month.padStart(2, '0')
    const d = day.trim().padStart(2, '0')
    return `${y}-${m}-${d}`
  }

  const getTob = () => {
    if (unknownTime) return '12:00'
    let h = parseInt(hour) || 12
    const mins = (minute || '00').padStart(2, '0')
    if (ampm === 'PM' && h !== 12) h += 12
    if (ampm === 'AM' && h === 12) h = 0
    return `${String(h).padStart(2, '0')}:${mins}`
  }

  const getPob = () => {
    if (selectedPlace) return selectedPlace.display
    return `${city.trim()}${country && country !== 'India' ? ', ' + country : ''}`
  }

  // Debounced place search via /geocode API
  const searchPlace = useCallback((query) => {
    if (searchTimer.current) clearTimeout(searchTimer.current)
    if (!query || query.length < 3) {
      setPlaceSuggestions([])
      return
    }
    setSearchingPlace(true)
    searchTimer.current = setTimeout(async () => {
      try {
        const res = await axios.get('/geocode', { params: { q: query } })
        setPlaceSuggestions(res.data.results || [])
      } catch {
        setPlaceSuggestions([])
      } finally {
        setSearchingPlace(false)
      }
    }, 800)  // 800ms debounce to avoid hammering geocode API
  }, [])

  const selectPlace = (place) => {
    setSelectedPlace(place)
    setCity(place.city || place.display.split(',')[0])
    setCountry(place.country || 'Other')
    setPlaceQuery(place.display)
    setPlaceSuggestions([])
  }

  const validateDate = () => {
    if (!day || !month || !year) return 'Please fill in day, month, and year.'
    const d = parseInt(day), y = parseInt(year)
    if (isNaN(d) || d < 1 || d > 31) return 'Day must be between 1 and 31.'
    if (isNaN(y) || y < 1900 || y > 2026) return 'Year must be between 1900 and 2026.'
    return null
  }

  const validateTime = () => {
    if (unknownTime) return null
    if (!hour) return 'Please enter the hour.'
    const h = parseInt(hour)
    if (isNaN(h) || h < 1 || h > 12) return 'Hour must be between 1 and 12.'
    return null
  }

  const validatePlace = () => {
    if (selectedPlace) return null // Geocoded place is always valid
    if (!city.trim() && !placeQuery.trim()) return 'Please search for your birth city.'
    if ((city.trim() || placeQuery.trim()).length < 2) return 'City name is too short.'
    return null
  }

  const handleNextStep = () => {
    setError(null)
    if (step === 'date') {
      const err = validateDate()
      if (err) { setError(err); return }
      setStep('time')
    } else if (step === 'time') {
      const err = validateTime()
      if (err) { setError(err); return }
      setStep('place')
    } else if (step === 'place') {
      const err = validatePlace()
      if (err) { setError(err); return }
      setStep('ayanamsha')
    } else if (step === 'ayanamsha') {
      setStep('reliability')
    } else if (step === 'reliability') {
      setStep('confirm')
    }
  }

  const handleCompute = async () => {
    setIsLoading(true)
    setError(null)
    try {
      const dob = getDob()
      const tob = getTob()
      // Send coordinates directly if user selected from autocomplete
      const pob = selectedPlace
        ? { name: selectedPlace.display, latitude: selectedPlace.lat, longitude: selectedPlace.lon, timezone: selectedPlace.tz_name }
        : getPob()
      const result = await computeChart({
        name: name.trim() || undefined,
        gender: gender || undefined,
        dob, tob, pob,
        ayanamsha,
        source_reliability: reliability,
        session_id: sessionId
      })
      setChart(result.chart_digest, result.svg)
      setBirthData({ name: name.trim() || 'Native', gender: gender || undefined, dob, tob, pob, source_reliability: reliability, ayanamsha })
      setTrustScore(10)
      setCurrentScreen('chart')
      navigate('/chart')
    } catch (err) {
      setError('Failed to compute chart. Please check your details.')
    } finally {
      setIsLoading(false)
    }
  }

  const inputClass = "w-full bg-surface-container border border-outline-variant/30 rounded-xl px-4 py-3 text-on-surface font-body text-sm placeholder:text-on-surface-variant/50 focus:outline-none focus:border-secondary transition-colors"
  const selectClass = "w-full bg-surface-container border border-outline-variant/30 rounded-xl px-4 py-3 text-on-surface font-body text-sm focus:outline-none focus:border-secondary appearance-none"

  return (
    <div className="min-h-screen bg-surface px-4 max-w-lg mx-auto flex flex-col safe-area-top safe-area-bottom">

      {/* Header */}
      <header className="pt-6 pb-2 text-center">
        <h1 className="text-primary font-headline text-2xl italic tracking-tight">JyotishAI</h1>
        <p className="text-on-surface-variant text-xs font-body mt-1">Vedic Astrology Intelligence</p>
      </header>

      {/* Progress dots */}
      <nav aria-label="Form progress" className="flex items-center justify-center gap-2 py-4 mb-2">
        {STEPS.map((s, i) => (
          <button
            key={s}
            onClick={() => i < stepIndex && setStep(s)}
            aria-label={`Step ${i + 1}: ${s.charAt(0).toUpperCase() + s.slice(1)}${s === step ? ' (current)' : ''}`}
            aria-current={s === step ? 'step' : undefined}
            disabled={i >= stepIndex}
            className={`rounded-full transition-all duration-300 ${
              s === step ? 'w-6 h-2 bg-primary' :
              i < stepIndex ? 'w-2 h-2 bg-primary/40 cursor-pointer hover:bg-primary/60' :
              'w-2 h-2 bg-outline-variant/30'
            }`}
          />
        ))}
      </nav>

      <AnimatePresence mode="wait">

        {/* STEP 1: DATE */}
        {step === 'date' && (
          <motion.div key="date"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="bg-surface-container-low rounded-2xl p-6 mb-4 shadow-card"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-10 h-10 rounded-full bg-secondary-container flex items-center justify-center flex-shrink-0">
                <Calendar size={18} className="text-on-secondary-container" />
              </div>
              <div>
                <p className="text-on-surface font-headline text-base mb-0.5">What is your date of birth?</p>
                <p className="text-on-surface-variant text-xs font-body">The exact date determines planetary positions within a sign.</p>
              </div>
            </div>

            <div className="mb-4">
              <input
                type="text"
                placeholder="Your name (optional)"
                value={name}
                onChange={e => setName(e.target.value)}
                className={inputClass + " mb-3"}
              />
              <div>
                <label className="text-on-surface-variant text-xs font-label mb-1.5 block">Gender</label>
                <div className="flex gap-2">
                  {[
                    { id: 'male', label: 'Male', desc: 'Venus = spouse karaka' },
                    { id: 'female', label: 'Female', desc: 'Jupiter = spouse karaka' }
                  ].map(g => (
                    <button
                      key={g.id}
                      type="button"
                      onClick={() => setGender(g.id)}
                      className={`flex-1 py-2.5 rounded-xl border text-sm font-body font-medium transition-all ${
                        gender === g.id
                          ? 'border-primary bg-primary/5 text-primary'
                          : 'border-outline-variant/30 text-on-surface-variant hover:border-outline-variant'
                      }`}
                    >
                      {g.label}
                      {gender === g.id && (
                        <span className="block text-[10px] text-primary/70 font-label mt-0.5">{g.desc}</span>
                      )}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-3 mb-4">
              <div>
                <label className="text-on-surface-variant text-xs font-label mb-1 block">Day</label>
                <input
                  type="number"
                  placeholder="15"
                  min="1" max="31"
                  value={day}
                  onChange={e => setDay(e.target.value)}
                  className={inputClass + " text-center"}
                />
              </div>
              <div>
                <label className="text-on-surface-variant text-xs font-label mb-1 block">Month</label>
                <select
                  value={month}
                  onChange={e => setMonth(e.target.value)}
                  className={selectClass + " text-center"}
                >
                  <option value="">Month</option>
                  {MONTHS.map(m => <option key={m.val} value={m.val}>{m.label}</option>)}
                </select>
              </div>
              <div>
                <label className="text-on-surface-variant text-xs font-label mb-1 block">Year</label>
                <input
                  type="number"
                  placeholder="1978"
                  min="1900" max="2026"
                  value={year}
                  onChange={e => setYear(e.target.value)}
                  className={inputClass + " text-center"}
                />
              </div>
            </div>

            {error && <p className="text-error text-xs mb-3 font-body">{error}</p>}

            <button onClick={handleNextStep} className="w-full py-3.5 btn-primary flex items-center justify-center gap-2">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 2: TIME */}
        {step === 'time' && (
          <motion.div key="time"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="bg-surface-container-low rounded-2xl p-6 mb-4 shadow-card"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-10 h-10 rounded-full bg-secondary-container flex items-center justify-center flex-shrink-0">
                <Clock size={18} className="text-on-secondary-container" />
              </div>
              <div>
                <p className="text-on-surface font-headline text-base mb-0.5">What time were you born?</p>
                <p className="text-on-surface-variant text-xs font-body">Birth time determines the Lagna (ascendant), which changes every ~2 hours.</p>
              </div>
            </div>

            <div className={`grid grid-cols-3 gap-3 mb-3 transition-opacity ${unknownTime ? 'opacity-40 pointer-events-none' : ''}`}>
              <div>
                <label className="text-on-surface-variant text-xs font-label mb-1 block">Hour</label>
                <input
                  type="number" placeholder="12" min="1" max="12" value={hour}
                  onChange={e => setHour(e.target.value)}
                  className={inputClass + " text-center"}
                />
              </div>
              <div>
                <label className="text-on-surface-variant text-xs font-label mb-1 block">Minute</label>
                <input
                  type="number" placeholder="45" min="0" max="59" value={minute}
                  onChange={e => setMinute(e.target.value)}
                  className={inputClass + " text-center"}
                />
              </div>
              <div>
                <label className="text-on-surface-variant text-xs font-label mb-1 block">AM / PM</label>
                <div className="flex rounded-xl overflow-hidden border border-outline-variant/30">
                  {['AM', 'PM'].map(p => (
                    <button key={p} onClick={() => setAmpm(p)}
                      className={`flex-1 py-3 text-sm font-label font-medium transition-all ${ampm === p ? 'bg-primary-container text-on-primary' : 'bg-surface-container text-on-surface-variant hover:text-on-surface'}`}
                    >{p}</button>
                  ))}
                </div>
              </div>
            </div>

            <button onClick={() => setUnknownTime(!unknownTime)}
              className={`w-full py-2.5 rounded-xl border text-sm font-body font-medium mb-4 transition-all ${unknownTime ? 'border-secondary bg-secondary-container/30 text-secondary' : 'border-outline-variant/30 text-on-surface-variant hover:border-outline-variant'}`}
            >
              {unknownTime ? '✓ Using noon (12:00) as default' : "I don't know my exact birth time"}
            </button>

            {unknownTime && (
              <p className="text-secondary text-xs mb-3 px-1 font-body">
                Using 12:00 noon. Lagna will be approximate — you can refine later with chart rectification.
              </p>
            )}

            {error && <p className="text-error text-xs mb-3">{error}</p>}

            <button onClick={handleNextStep} className="w-full py-3.5 btn-primary flex items-center justify-center gap-2">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 3: PLACE */}
        {step === 'place' && (
          <motion.div key="place"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="bg-surface-container-low rounded-2xl p-6 mb-4 shadow-card"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-10 h-10 rounded-full bg-secondary-container flex items-center justify-center flex-shrink-0">
                <MapPin size={18} className="text-on-secondary-container" />
              </div>
              <div>
                <p className="text-on-surface font-headline text-base mb-0.5">Where were you born?</p>
                <p className="text-on-surface-variant text-xs font-body">City determines latitude/longitude for the Lagna calculation.</p>
              </div>
            </div>

            <div className="space-y-3 mb-4">
              <div className="relative">
                <label className="text-on-surface-variant text-xs font-label mb-1 block">Search your birth place</label>
                <div className="relative">
                  <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant/50" />
                  <input
                    type="text"
                    placeholder="Type city name... e.g. Karimnagar, London, Dubai"
                    value={placeQuery}
                    onChange={e => {
                      setPlaceQuery(e.target.value)
                      setSelectedPlace(null)
                      searchPlace(e.target.value)
                    }}
                    className={`${inputClass} pl-9`}
                  />
                  {searchingPlace && <Loader2 size={14} className="absolute right-3 top-1/2 -translate-y-1/2 animate-spin text-primary" />}
                </div>

                {/* Autocomplete dropdown */}
                {placeSuggestions.length > 0 && !selectedPlace && (
                  <div className="absolute z-50 w-full mt-1 bg-surface border border-outline-variant/30 rounded-xl shadow-lg overflow-hidden max-h-48 overflow-y-auto">
                    {placeSuggestions.map((place, i) => (
                      <button
                        key={i}
                        onClick={() => selectPlace(place)}
                        className="w-full text-left px-3 py-2.5 hover:bg-primary-container/30 transition-colors border-b border-outline-variant/10 last:border-0"
                      >
                        <span className="text-sm text-on-surface font-medium block">{place.city || place.display.split(',')[0]}</span>
                        <span className="text-[10px] text-on-surface-variant">{place.display}</span>
                        <span className="text-[9px] text-primary float-right mt-1">
                          {place.lat.toFixed(2)}°N, {place.lon.toFixed(2)}°E · UTC{place.tz_offset >= 0 ? '+' : ''}{place.tz_offset}
                        </span>
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {/* Selected place confirmation */}
              {selectedPlace && (
                <div className="p-2.5 bg-tertiary-container/30 rounded-xl border border-tertiary/30">
                  <div className="flex items-center gap-2">
                    <CheckCircle size={14} className="text-tertiary" />
                    <span className="text-xs text-tertiary font-semibold">Location confirmed</span>
                  </div>
                  <p className="text-[10px] text-on-surface-variant mt-1">{selectedPlace.display}</p>
                  <p className="text-[10px] text-tertiary mt-0.5">
                    {selectedPlace.lat.toFixed(4)}°N, {selectedPlace.lon.toFixed(4)}°E · {selectedPlace.tz_name} (UTC{selectedPlace.tz_offset >= 0 ? '+' : ''}{selectedPlace.tz_offset})
                  </p>
                </div>
              )}

              {/* Manual fallback */}
              {!selectedPlace && placeQuery.length >= 2 && placeSuggestions.length === 0 && !searchingPlace && (
                <div className="space-y-2">
                  <p className="text-xs text-on-surface-variant">Or enter manually:</p>
                  <div className="grid grid-cols-2 gap-2">
                    <div>
                      <label className="text-on-surface-variant text-[10px] font-label mb-0.5 block">Country</label>
                      <select value={country} onChange={e => setCountry(e.target.value)} className={selectClass}>
                        {COUNTRIES.map(c => <option key={c} value={c}>{c}</option>)}
                      </select>
                    </div>
                    <div>
                      <label className="text-on-surface-variant text-[10px] font-label mb-0.5 block">City</label>
                      <input type="text" placeholder="City name" value={city}
                        onChange={e => setCity(e.target.value)} className={inputClass} />
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="bg-surface-container rounded-xl p-3 mb-4">
              <p className="text-on-surface-variant text-xs flex items-center gap-1.5 font-body">
                <Globe size={11} />
                {selectedPlace
                  ? `Precise coordinates: ${selectedPlace.lat.toFixed(4)}°N, ${selectedPlace.lon.toFixed(4)}°E`
                  : 'Search any city worldwide. We use Swiss Ephemeris with precise geocoordinates.'}
              </p>
            </div>

            {error && <p className="text-error text-xs mb-3">{error}</p>}

            <button onClick={handleNextStep} className="w-full py-3.5 btn-primary flex items-center justify-center gap-2">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 4: AYANAMSHA */}
        {step === 'ayanamsha' && (
          <motion.div key="ayanamsha"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="bg-surface-container-low rounded-2xl p-6 mb-4 shadow-card"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-10 h-10 rounded-full bg-secondary-container flex items-center justify-center flex-shrink-0">
                <span className="text-on-secondary-container text-xs font-headline font-bold">Ay</span>
              </div>
              <div>
                <p className="text-on-surface font-headline text-base mb-0.5">Which ayanamsha tradition?</p>
                <p className="text-on-surface-variant text-xs font-body">Ayanamsha is the offset between tropical and sidereal zodiac.</p>
              </div>
            </div>

            <div className="space-y-2 mb-4">
              {AYANAMSHA_OPTIONS.map(opt => (
                <button
                  key={opt.id}
                  onClick={() => setAyanamsha(opt.id)}
                  className={`w-full text-left p-4 rounded-xl border transition-all ${
                    ayanamsha === opt.id
                      ? 'border-primary bg-primary/5'
                      : 'border-outline-variant/30 bg-surface-container hover:border-outline-variant'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className={`text-sm font-body font-medium ${ayanamsha === opt.id ? 'text-primary' : 'text-on-surface'}`}>
                      {opt.label}
                    </span>
                    <div className="flex items-center gap-2">
                      {opt.recommended && (
                        <span className="text-[10px] px-2 py-0.5 bg-tertiary/10 text-tertiary rounded-full font-label">Recommended</span>
                      )}
                      {ayanamsha === opt.id && <CheckCircle size={14} className="text-primary" />}
                    </div>
                  </div>
                  <p className="text-on-surface-variant text-xs font-body">{opt.subtitle}</p>
                  {ayanamsha === opt.id && (
                    <p className="text-on-surface-variant/70 text-xs mt-1.5 font-body">{opt.detail}</p>
                  )}
                </button>
              ))}
            </div>

            <button onClick={handleNextStep} className="w-full py-3.5 btn-primary flex items-center justify-center gap-2">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 5: RELIABILITY */}
        {step === 'reliability' && (
          <motion.div key="reliability"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="bg-surface-container-low rounded-2xl p-6 mb-4 shadow-card"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-10 h-10 rounded-full bg-secondary-container flex items-center justify-center flex-shrink-0">
                <span className="text-on-secondary-container text-sm font-headline">?</span>
              </div>
              <div>
                <p className="text-on-surface font-headline text-base mb-0.5">Birth Time Reliability</p>
                <p className="text-on-surface-variant text-xs font-body">This sets the precision model for your chart.</p>
              </div>
            </div>

            <div className="space-y-2 mb-4">
              {RELIABILITY_OPTIONS.map(({ id, label, subtitle, icon: Icon }) => (
                <button key={id} onClick={() => setReliability(id)}
                  className={`w-full flex items-center gap-4 p-4 rounded-xl border transition-all ${
                    reliability === id
                      ? 'border-primary bg-primary/5'
                      : 'border-outline-variant/30 bg-surface-container hover:border-outline-variant'
                  }`}
                >
                  <Icon size={18} className={reliability === id ? 'text-primary' : 'text-on-surface-variant'} />
                  <div className="text-left">
                    <div className={`text-sm font-body font-medium ${reliability === id ? 'text-primary' : 'text-on-surface'}`}>{label}</div>
                    <div className="text-xs text-on-surface-variant font-label">{subtitle}</div>
                  </div>
                  {reliability === id && <CheckCircle size={14} className="text-primary ml-auto" />}
                </button>
              ))}
            </div>

            <button onClick={handleNextStep} className="w-full py-3.5 btn-primary flex items-center justify-center gap-2">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 6: CONFIRM + COMPUTE */}
        {step === 'confirm' && (
          <motion.div key="confirm"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
          >
            <div className="bg-surface-container-low rounded-2xl p-6 mb-4 shadow-card">
              <div className="flex items-center gap-3 mb-4">
                <CheckCircle size={20} className="text-tertiary" />
                <p className="text-on-surface font-headline text-base">Confirm your birth details</p>
              </div>

              <div className="space-y-2.5 mb-5">
                {name && (
                  <div className="flex justify-between text-sm">
                    <span className="text-on-surface-variant font-label">Name</span>
                    <span className="text-on-surface font-body font-medium">{name}</span>
                  </div>
                )}
                {gender && (
                  <div className="flex justify-between text-sm">
                    <span className="text-on-surface-variant font-label">Gender</span>
                    <span className="text-on-surface font-body font-medium capitalize">{gender}</span>
                  </div>
                )}
                <div className="flex justify-between text-sm">
                  <span className="text-on-surface-variant font-label">Date</span>
                  <span className="text-on-surface font-body font-medium">
                    {day} {MONTHS.find(m => m.val === month)?.label} {year}
                  </span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-on-surface-variant font-label">Time</span>
                  <span className={`font-body font-medium ${unknownTime ? 'text-secondary' : 'text-on-surface'}`}>
                    {unknownTime ? '12:00 noon (approximate)' : `${hour}:${(minute || '00').padStart(2, '0')} ${ampm}`}
                  </span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-on-surface-variant font-label">Place</span>
                  <span className="text-on-surface font-body font-medium">{city}, {country}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-on-surface-variant font-label">Ayanamsha</span>
                  <span className="text-secondary font-body font-medium">{AYANAMSHA_OPTIONS.find(a => a.id === ayanamsha)?.label}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-on-surface-variant font-label">Time source</span>
                  <span className="text-on-surface font-body font-medium capitalize">{reliability.replace(/_/g, ' ')}</span>
                </div>
              </div>

              <div className="flex gap-2">
                <button onClick={() => setStep('date')}
                  className="flex-1 py-2.5 rounded-xl border border-outline-variant/30 text-on-surface-variant text-sm font-body hover:border-outline-variant transition-all"
                >
                  Edit
                </button>
                <button onClick={handleCompute} disabled={isLoading}
                  className="flex-[2] py-3.5 btn-primary flex items-center justify-center gap-2 disabled:opacity-60"
                >
                  {isLoading
                    ? <><Loader2 size={16} className="animate-spin" /> Computing chart...</>
                    : 'Cast my chart'
                  }
                </button>
              </div>

              {error && <p className="text-error text-xs mt-3 text-center font-body">{error}</p>}
            </div>

            <p className="text-on-surface-variant/60 text-xs text-center font-label">
              Swiss Ephemeris · {AYANAMSHA_OPTIONS.find(a => a.id === ayanamsha)?.label} · Placidus houses
            </p>
          </motion.div>
        )}

      </AnimatePresence>

      {/* Back button */}
      {stepIndex > 0 && (
        <button
          onClick={() => setStep(STEPS[stepIndex - 1])}
          className="text-on-surface-variant text-xs text-center mt-2 hover:text-on-surface transition-colors font-label"
        >
          ← Back
        </button>
      )}
    </div>
  )
}
