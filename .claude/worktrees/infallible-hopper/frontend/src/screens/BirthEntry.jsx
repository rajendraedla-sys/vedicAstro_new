import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useStore } from '../store'
import { computeChart } from '../lib/api'
import { Hospital, FileText, Heart, Loader2, CheckCircle, ChevronRight, MapPin, Clock, Calendar, Globe } from 'lucide-react'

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
  { id: 'hospital_record', label: 'Hospital record', subtitle: '±2 min', icon: Hospital },
  { id: 'birth_certificate', label: 'Birth certificate', subtitle: '±15 min', icon: FileText },
  { id: 'mothers_memory', label: "Mother's memory", subtitle: 'Approximate', icon: Heart }
]

const STEPS = ['date', 'time', 'place', 'ayanamsha', 'reliability', 'confirm']

export default function BirthEntry() {
  const navigate = useNavigate()
  const { sessionId, setChart, setBirthData, setTrustScore, setCurrentScreen } = useStore()

  const [step, setStep] = useState('date')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [name, setName] = useState('')

  // Date fields
  const [day, setDay] = useState('')
  const [month, setMonth] = useState('')
  const [year, setYear] = useState('')

  // Time fields
  const [hour, setHour] = useState('')
  const [minute, setMinute] = useState('')
  const [ampm, setAmpm] = useState('AM')
  const [unknownTime, setUnknownTime] = useState(false)

  // Place fields
  const [city, setCity] = useState('')
  const [country, setCountry] = useState('India')

  // Preferences
  const [ayanamsha, setAyanamsha] = useState('Lahiri')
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

  const getPob = () => `${city.trim()}${country && country !== 'India' ? ', ' + country : ''}`

  const validateDate = () => {
    if (!day || !month || !year) return 'Please fill in day, month, and year.'
    const d = parseInt(day), y = parseInt(year)
    if (isNaN(d) || d < 1 || d > 31) return 'Day must be between 1 and 31.'
    if (isNaN(y) || y < 1900 || y > 2025) return 'Year must be between 1900 and 2025.'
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
    if (!city.trim()) return 'Please enter your birth city.'
    if (city.trim().length < 2) return 'City name is too short.'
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
      const pob = getPob()
      const result = await computeChart({
        name: name.trim() || undefined,
        dob, tob, pob,
        ayanamsha,
        source_reliability: reliability,
        session_id: sessionId
      })
      setChart(result.chart_digest, result.svg)
      setBirthData({ dob, tob, pob, source_reliability: reliability, ayanamsha })
      setTrustScore(10)
      setCurrentScreen('chart')
      navigate('/chart')
    } catch (err) {
      setError('Failed to compute chart. Please check your details.')
    } finally {
      setIsLoading(false)
    }
  }

  const stepLabel = (s) => {
    const idx = STEPS.indexOf(s)
    return idx <= stepIndex ? 'completed-or-active' : 'upcoming'
  }

  return (
    <div className="min-h-screen pt-16 pb-24 px-4 max-w-lg mx-auto flex flex-col">

      {/* Progress dots */}
      <div className="flex items-center justify-center gap-2 py-4 mb-2">
        {STEPS.map((s, i) => (
          <button
            key={s}
            onClick={() => i < stepIndex && setStep(s)}
            className={`rounded-full transition-all duration-300 ${
              s === step ? 'w-6 h-2 bg-cosmic-400' :
              i < stepIndex ? 'w-2 h-2 bg-cosmic-600/60 cursor-pointer hover:bg-cosmic-500' :
              'w-2 h-2 bg-slate-700'
            }`}
          />
        ))}
      </div>

      <AnimatePresence mode="wait">

        {/* STEP 1: DATE */}
        {step === 'date' && (
          <motion.div key="date"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="glass-panel p-6 mb-4"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-8 h-8 rounded-full bg-cosmic-600/30 border border-cosmic-500/50 flex items-center justify-center flex-shrink-0 mt-0.5">
                <Calendar size={14} className="text-cosmic-400" />
              </div>
              <div>
                <p className="text-slate-200 text-sm font-medium mb-0.5">What is your date of birth?</p>
                <p className="text-slate-500 text-xs">The exact date determines planetary positions within a sign.</p>
              </div>
            </div>

            <div className="mb-4">
              <input
                type="text"
                placeholder="Your name (optional)"
                value={name}
                onChange={e => setName(e.target.value)}
                className="w-full bg-slate-800/50 border border-slate-600/50 rounded-xl px-4 py-2.5 text-slate-200 text-sm placeholder:text-slate-500 mb-3 focus:outline-none focus:border-cosmic-500/70"
              />
            </div>

            <div className="grid grid-cols-3 gap-3 mb-4">
              <div>
                <label className="text-slate-500 text-xs mb-1 block">Day</label>
                <input
                  type="number"
                  placeholder="15"
                  min="1" max="31"
                  value={day}
                  onChange={e => setDay(e.target.value)}
                  className="w-full bg-slate-800/50 border border-slate-600/50 rounded-xl px-3 py-3 text-slate-200 text-center text-sm focus:outline-none focus:border-cosmic-500/70"
                />
              </div>
              <div>
                <label className="text-slate-500 text-xs mb-1 block">Month</label>
                <select
                  value={month}
                  onChange={e => setMonth(e.target.value)}
                  className="w-full bg-slate-800/50 border border-slate-600/50 rounded-xl px-2 py-3 text-slate-200 text-sm focus:outline-none focus:border-cosmic-500/70 appearance-none text-center"
                >
                  <option value="">Month</option>
                  {MONTHS.map(m => <option key={m.val} value={m.val}>{m.label}</option>)}
                </select>
              </div>
              <div>
                <label className="text-slate-500 text-xs mb-1 block">Year</label>
                <input
                  type="number"
                  placeholder="1978"
                  min="1900" max="2025"
                  value={year}
                  onChange={e => setYear(e.target.value)}
                  className="w-full bg-slate-800/50 border border-slate-600/50 rounded-xl px-3 py-3 text-slate-200 text-center text-sm focus:outline-none focus:border-cosmic-500/70"
                />
              </div>
            </div>

            {error && <p className="text-red-400 text-xs mb-3">{error}</p>}

            <button onClick={handleNextStep} className="w-full py-3 rounded-xl bg-cosmic-600 hover:bg-cosmic-500 text-white font-medium text-sm flex items-center justify-center gap-2 transition-all">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 2: TIME */}
        {step === 'time' && (
          <motion.div key="time"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="glass-panel p-6 mb-4"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-8 h-8 rounded-full bg-cosmic-600/30 border border-cosmic-500/50 flex items-center justify-center flex-shrink-0 mt-0.5">
                <Clock size={14} className="text-cosmic-400" />
              </div>
              <div>
                <p className="text-slate-200 text-sm font-medium mb-0.5">What time were you born?</p>
                <p className="text-slate-500 text-xs">Birth time determines the Lagna (ascendant), which changes every ~2 hours.</p>
              </div>
            </div>

            <div className={`grid grid-cols-3 gap-3 mb-3 transition-opacity ${unknownTime ? 'opacity-40 pointer-events-none' : ''}`}>
              <div>
                <label className="text-slate-500 text-xs mb-1 block">Hour</label>
                <input
                  type="number" placeholder="12" min="1" max="12" value={hour}
                  onChange={e => setHour(e.target.value)}
                  className="w-full bg-slate-800/50 border border-slate-600/50 rounded-xl px-3 py-3 text-slate-200 text-center text-sm focus:outline-none focus:border-cosmic-500/70"
                />
              </div>
              <div>
                <label className="text-slate-500 text-xs mb-1 block">Minute</label>
                <input
                  type="number" placeholder="45" min="0" max="59" value={minute}
                  onChange={e => setMinute(e.target.value)}
                  className="w-full bg-slate-800/50 border border-slate-600/50 rounded-xl px-3 py-3 text-slate-200 text-center text-sm focus:outline-none focus:border-cosmic-500/70"
                />
              </div>
              <div>
                <label className="text-slate-500 text-xs mb-1 block">AM / PM</label>
                <div className="flex rounded-xl overflow-hidden border border-slate-600/50">
                  {['AM', 'PM'].map(p => (
                    <button key={p} onClick={() => setAmpm(p)}
                      className={`flex-1 py-3 text-sm font-medium transition-all ${ampm === p ? 'bg-cosmic-600 text-white' : 'bg-slate-800/50 text-slate-400 hover:text-slate-200'}`}
                    >{p}</button>
                  ))}
                </div>
              </div>
            </div>

            <button onClick={() => setUnknownTime(!unknownTime)}
              className={`w-full py-2.5 rounded-xl border text-sm font-medium mb-4 transition-all ${unknownTime ? 'border-cosmic-500/70 bg-cosmic-500/20 text-cosmic-300' : 'border-slate-600/50 text-slate-400 hover:border-slate-500'}`}
            >
              {unknownTime ? '✓ Using noon (12:00) as default' : "I don't know my exact birth time"}
            </button>

            {unknownTime && (
              <p className="text-amber-400/70 text-xs mb-3 px-1">
                Using 12:00 noon. Lagna will be approximate — you can refine later with chart rectification.
              </p>
            )}

            {error && <p className="text-red-400 text-xs mb-3">{error}</p>}

            <button onClick={handleNextStep} className="w-full py-3 rounded-xl bg-cosmic-600 hover:bg-cosmic-500 text-white font-medium text-sm flex items-center justify-center gap-2 transition-all">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 3: PLACE */}
        {step === 'place' && (
          <motion.div key="place"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="glass-panel p-6 mb-4"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-8 h-8 rounded-full bg-cosmic-600/30 border border-cosmic-500/50 flex items-center justify-center flex-shrink-0 mt-0.5">
                <MapPin size={14} className="text-cosmic-400" />
              </div>
              <div>
                <p className="text-slate-200 text-sm font-medium mb-0.5">Where were you born?</p>
                <p className="text-slate-500 text-xs">City determines latitude/longitude for the Lagna calculation.</p>
              </div>
            </div>

            <div className="space-y-3 mb-4">
              <div>
                <label className="text-slate-500 text-xs mb-1 block">Country</label>
                <select
                  value={country}
                  onChange={e => setCountry(e.target.value)}
                  className="w-full bg-slate-800/50 border border-slate-600/50 rounded-xl px-4 py-3 text-slate-200 text-sm focus:outline-none focus:border-cosmic-500/70"
                >
                  {COUNTRIES.map(c => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>
              <div>
                <label className="text-slate-500 text-xs mb-1 block">City / Town</label>
                <input
                  type="text"
                  placeholder={country === 'India' ? 'e.g. Karimnagar, Hyderabad, Mumbai' : 'e.g. London, New York'}
                  value={city}
                  onChange={e => setCity(e.target.value)}
                  className="w-full bg-slate-800/50 border border-slate-600/50 rounded-xl px-4 py-3 text-slate-200 text-sm placeholder:text-slate-500 focus:outline-none focus:border-cosmic-500/70"
                />
              </div>
            </div>

            <div className="bg-slate-800/40 rounded-xl p-3 mb-4">
              <p className="text-slate-500 text-xs flex items-center gap-1.5">
                <Globe size={11} />
                We use Swiss Ephemeris with precise geocoordinates for {country === 'India' ? '100+ Indian cities' : 'international cities'}.
                If your city is not found, the nearest major city will be used.
              </p>
            </div>

            {error && <p className="text-red-400 text-xs mb-3">{error}</p>}

            <button onClick={handleNextStep} className="w-full py-3 rounded-xl bg-cosmic-600 hover:bg-cosmic-500 text-white font-medium text-sm flex items-center justify-center gap-2 transition-all">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 4: AYANAMSHA */}
        {step === 'ayanamsha' && (
          <motion.div key="ayanamsha"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="glass-panel p-6 mb-4"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-8 h-8 rounded-full bg-gold-500/20 border border-gold-500/40 flex items-center justify-center flex-shrink-0 mt-0.5">
                <span className="text-gold-400 text-xs font-bold">Ay</span>
              </div>
              <div>
                <p className="text-slate-200 text-sm font-medium mb-0.5">Which ayanamsha tradition?</p>
                <p className="text-slate-500 text-xs">Ayanamsha is the offset between tropical and sidereal zodiac. BV Raman differs by 1.45° from Lahiri — enough to shift a borderline lagna.</p>
              </div>
            </div>

            <div className="space-y-2 mb-4">
              {AYANAMSHA_OPTIONS.map(opt => (
                <button
                  key={opt.id}
                  onClick={() => setAyanamsha(opt.id)}
                  className={`w-full text-left p-4 rounded-xl border transition-all ${
                    ayanamsha === opt.id
                      ? 'border-cosmic-500/70 bg-cosmic-500/15'
                      : 'border-slate-600/40 bg-slate-800/30 hover:border-slate-500/60'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className={`text-sm font-medium ${ayanamsha === opt.id ? 'text-cosmic-300' : 'text-slate-200'}`}>
                      {opt.label}
                    </span>
                    <div className="flex items-center gap-2">
                      {opt.recommended && (
                        <span className="text-[10px] px-2 py-0.5 bg-green-500/20 text-green-400 rounded-full">Recommended</span>
                      )}
                      {ayanamsha === opt.id && <CheckCircle size={14} className="text-cosmic-400" />}
                    </div>
                  </div>
                  <p className="text-slate-400 text-xs">{opt.subtitle}</p>
                  {ayanamsha === opt.id && (
                    <p className="text-slate-500 text-xs mt-1.5">{opt.detail}</p>
                  )}
                </button>
              ))}
            </div>

            <button onClick={handleNextStep} className="w-full py-3 rounded-xl bg-cosmic-600 hover:bg-cosmic-500 text-white font-medium text-sm flex items-center justify-center gap-2 transition-all">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 5: RELIABILITY */}
        {step === 'reliability' && (
          <motion.div key="reliability"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
            className="glass-panel p-6 mb-4"
          >
            <div className="flex items-start gap-3 mb-5">
              <div className="w-8 h-8 rounded-full bg-cosmic-600/30 border border-cosmic-500/50 flex items-center justify-center flex-shrink-0 mt-0.5">
                <span className="text-cosmic-400 text-xs font-bold">?</span>
              </div>
              <div>
                <p className="text-slate-200 text-sm font-medium mb-0.5">How did you learn your birth time?</p>
                <p className="text-slate-500 text-xs">This sets the precision model for your chart and affects prediction confidence.</p>
              </div>
            </div>

            <div className="space-y-2 mb-4">
              {RELIABILITY_OPTIONS.map(({ id, label, subtitle, icon: Icon }) => (
                <button key={id} onClick={() => setReliability(id)}
                  className={`w-full flex items-center gap-4 p-4 rounded-xl border transition-all ${
                    reliability === id
                      ? 'border-cosmic-500/70 bg-cosmic-500/15'
                      : 'border-slate-600/40 bg-slate-800/30 hover:border-slate-500/60'
                  }`}
                >
                  <Icon size={18} className={reliability === id ? 'text-cosmic-400' : 'text-slate-500'} />
                  <div className="text-left">
                    <div className={`text-sm font-medium ${reliability === id ? 'text-cosmic-300' : 'text-slate-200'}`}>{label}</div>
                    <div className="text-xs text-slate-500">{subtitle}</div>
                  </div>
                  {reliability === id && <CheckCircle size={14} className="text-cosmic-400 ml-auto" />}
                </button>
              ))}
            </div>

            <button onClick={handleNextStep} className="w-full py-3 rounded-xl bg-cosmic-600 hover:bg-cosmic-500 text-white font-medium text-sm flex items-center justify-center gap-2 transition-all">
              Continue <ChevronRight size={16} />
            </button>
          </motion.div>
        )}

        {/* STEP 6: CONFIRM + COMPUTE */}
        {step === 'confirm' && (
          <motion.div key="confirm"
            initial={{ opacity: 0, x: 32 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -32 }}
          >
            <div className="glass-panel p-6 mb-4">
              <div className="flex items-center gap-3 mb-4">
                <CheckCircle size={20} className="text-green-400" />
                <p className="text-slate-200 text-sm font-medium">Confirm your birth details</p>
              </div>

              <div className="space-y-2.5 mb-5">
                {name && (
                  <div className="flex justify-between text-sm">
                    <span className="text-slate-500">Name</span>
                    <span className="text-slate-200 font-medium">{name}</span>
                  </div>
                )}
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Date</span>
                  <span className="text-slate-200 font-medium">
                    {day} {MONTHS.find(m => m.val === month)?.label} {year}
                  </span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Time</span>
                  <span className={`font-medium ${unknownTime ? 'text-amber-400' : 'text-slate-200'}`}>
                    {unknownTime ? '12:00 noon (approximate)' : `${hour}:${(minute || '00').padStart(2, '0')} ${ampm}`}
                  </span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Place</span>
                  <span className="text-slate-200 font-medium">{city}, {country}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Ayanamsha</span>
                  <span className="text-gold-400 font-medium">{AYANAMSHA_OPTIONS.find(a => a.id === ayanamsha)?.label}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Time source</span>
                  <span className="text-slate-200 font-medium capitalize">{reliability.replace(/_/g, ' ')}</span>
                </div>
              </div>

              <div className="flex gap-2">
                <button onClick={() => setStep('date')}
                  className="flex-1 py-2.5 rounded-xl border border-slate-600/50 text-slate-400 text-sm hover:border-slate-500 transition-all"
                >
                  Edit
                </button>
                <button onClick={handleCompute} disabled={isLoading}
                  className="flex-[2] py-3 rounded-xl bg-gold-500 hover:bg-gold-400 text-deep-900 font-bold text-sm flex items-center justify-center gap-2 disabled:opacity-60 transition-all"
                >
                  {isLoading
                    ? <><Loader2 size={16} className="animate-spin" /> Computing chart...</>
                    : 'Cast my chart ✦'
                  }
                </button>
              </div>

              {error && <p className="text-red-400 text-xs mt-3 text-center">{error}</p>}
            </div>

            <p className="text-slate-600 text-xs text-center">
              Swiss Ephemeris · {AYANAMSHA_OPTIONS.find(a => a.id === ayanamsha)?.label} · Placidus houses
            </p>
          </motion.div>
        )}

      </AnimatePresence>

      {/* Back button */}
      {stepIndex > 0 && (
        <button
          onClick={() => setStep(STEPS[stepIndex - 1])}
          className="text-slate-600 text-xs text-center mt-2 hover:text-slate-400 transition-colors"
        >
          ← Back
        </button>
      )}
    </div>
  )
}
