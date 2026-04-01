import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useStore } from '../store'
import {
  getNamePhonetics,
  analyzeNameDeep,
  analyzeFamilyNames,
  recordNameFeedback,
  getConjunctMappings
} from '../lib/api'

/**
 * NameAnalysisScreen
 *
 * Deep name-chart correlation analysis using Sanskrit phonetics.
 * Features:
 * - Phonetic analysis with conjunct consonant handling (Praveen -> Ra -> Libra)
 * - Multi-signifier matching against chart
 * - Family name analysis
 * - Learning system feedback
 */
export default function NameAnalysisScreen() {
  const navigate = useNavigate()
  const { chartDigest, sessionId } = useStore()

  const [activeTab, setActiveTab] = useState('single') // single, family, learn
  const [name, setName] = useState('')
  const [relation, setRelation] = useState('native')
  const [phonetics, setPhonetics] = useState(null)
  const [chartAnalysis, setChartAnalysis] = useState(null)
  const [familyNames, setFamilyNames] = useState({
    father: '',
    mother: '',
    spouse: '',
    child: ''
  })
  const [familyAnalysis, setFamilyAnalysis] = useState(null)
  const [conjuncts, setConjuncts] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [feedbackSent, setFeedbackSent] = useState(false)

  // Load conjunct mappings on mount
  useEffect(() => {
    getConjunctMappings().then(setConjuncts).catch(console.error)
  }, [])

  const analyzeName = async () => {
    if (!name.trim()) return

    setLoading(true)
    setError(null)
    setPhonetics(null)
    setChartAnalysis(null)
    setFeedbackSent(false)

    try {
      // Get phonetic analysis
      const phoneticResult = await getNamePhonetics(name)
      setPhonetics(phoneticResult)

      // If we have chart data, do deep analysis
      if (chartDigest) {
        const chartResult = await analyzeNameDeep(name, relation, chartDigest)
        setChartAnalysis(chartResult)
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message)
    } finally {
      setLoading(false)
    }
  }

  const analyzeFamily = async () => {
    if (!chartDigest) {
      setError('Please generate a chart first')
      return
    }

    // Filter out empty names
    const validNames = Object.fromEntries(
      Object.entries(familyNames).filter(([_, v]) => v.trim())
    )

    if (Object.keys(validNames).length === 0) {
      setError('Please enter at least one family member name')
      return
    }

    setLoading(true)
    setError(null)
    setFamilyAnalysis(null)

    try {
      const result = await analyzeFamilyNames(validNames, chartDigest)
      setFamilyAnalysis(result)
    } catch (err) {
      setError(err.response?.data?.detail || err.message)
    } finally {
      setLoading(false)
    }
  }

  const submitFeedback = async (confirmed, indicatedRashi = null) => {
    if (!chartDigest || !name) return

    try {
      await recordNameFeedback(name, relation, confirmed, chartDigest, indicatedRashi)
      setFeedbackSent(true)
    } catch (err) {
      console.error('Feedback error:', err)
    }
  }

  const relations = [
    { value: 'native', label: 'Self' },
    { value: 'father', label: 'Father' },
    { value: 'mother', label: 'Mother' },
    { value: 'spouse', label: 'Spouse' },
    { value: 'child', label: 'Child' },
    { value: 'elder_sibling', label: 'Elder Sibling' },
    { value: 'younger_sibling', label: 'Younger Sibling' }
  ]

  return (
    <div className="min-h-screen bg-surface pb-20">
      {/* Header */}
      <header className="bg-primary-container px-4 py-6">
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate(-1)}
            className="p-2 rounded-full hover:bg-white/10"
          >
            <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </button>
          <div>
            <h1 className="text-xl font-headline font-semibold">Name Analysis</h1>
            <p className="text-sm opacity-80">Sanskrit phonetics & chart correlation</p>
          </div>
        </div>
      </header>

      {/* Tabs */}
      <div className="flex border-b border-outline-variant">
        {[
          { id: 'single', label: 'Single Name' },
          { id: 'family', label: 'Family Names' },
          { id: 'learn', label: 'How It Works' }
        ].map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 py-3 text-sm font-medium transition-colors ${
              activeTab === tab.id
                ? 'text-primary border-b-2 border-primary'
                : 'text-on-surface-variant'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="p-4 space-y-4">
        {/* Single Name Tab */}
        {activeTab === 'single' && (
          <>
            {/* Input Section */}
            <div className="bg-surface-container rounded-xl p-4 space-y-4">
              <div>
                <label className="block text-sm font-medium text-on-surface-variant mb-1">
                  Name to Analyze
                </label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Enter name (e.g., Praveen, Krishna)"
                  className="w-full px-4 py-3 rounded-lg border border-outline-variant bg-surface focus:border-primary focus:ring-1 focus:ring-primary"
                  onKeyDown={(e) => e.key === 'Enter' && analyzeName()}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-on-surface-variant mb-1">
                  Relation to Native
                </label>
                <select
                  value={relation}
                  onChange={(e) => setRelation(e.target.value)}
                  className="w-full px-4 py-3 rounded-lg border border-outline-variant bg-surface focus:border-primary"
                >
                  {relations.map(r => (
                    <option key={r.value} value={r.value}>{r.label}</option>
                  ))}
                </select>
              </div>

              <button
                onClick={analyzeName}
                disabled={loading || !name.trim()}
                className="w-full py-3 bg-primary text-on-primary rounded-lg font-medium disabled:opacity-50"
              >
                {loading ? 'Analyzing...' : 'Analyze Name'}
              </button>
            </div>

            {error && (
              <div className="bg-error-container text-on-error-container p-4 rounded-xl">
                {error}
              </div>
            )}

            {/* Phonetic Results */}
            {phonetics && (
              <div className="bg-surface-container rounded-xl overflow-hidden">
                <div className="bg-tertiary-container px-4 py-3">
                  <h3 className="font-semibold">Phonetic Analysis: {phonetics.name}</h3>
                </div>

                <div className="p-4 space-y-4">
                  {phonetics.has_conjunct && (
                    <div className="bg-secondary-container/50 p-3 rounded-lg">
                      <div className="flex items-center gap-2 text-sm">
                        <span className="text-2xl">🔤</span>
                        <span>
                          Sanskrit conjunct detected: <strong>{phonetics.conjunct_type}</strong>
                        </span>
                      </div>
                    </div>
                  )}

                  {/* Dominant Interpretation */}
                  <div className="border border-primary/30 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium text-primary">Dominant Sound (Recommended)</h4>
                      <span className="px-2 py-1 bg-primary/10 text-primary text-xs rounded-full">
                        Traditional
                      </span>
                    </div>
                    <div className="grid grid-cols-3 gap-3 text-center">
                      <div>
                        <div className="text-2xl font-bold text-primary">
                          {phonetics.dominant.syllable.toUpperCase()}
                        </div>
                        <div className="text-xs text-on-surface-variant">Syllable</div>
                      </div>
                      <div>
                        <div className="text-lg font-semibold">
                          {phonetics.dominant.nakshatras[0] || '-'}
                        </div>
                        <div className="text-xs text-on-surface-variant">Nakshatra</div>
                      </div>
                      <div>
                        <div className="text-lg font-semibold text-tertiary">
                          {phonetics.dominant.rashis[0] || '-'}
                        </div>
                        <div className="text-xs text-on-surface-variant">Rashi</div>
                      </div>
                    </div>
                    {phonetics.dominant.explanation && (
                      <p className="mt-3 text-sm text-on-surface-variant">
                        {phonetics.dominant.explanation}
                      </p>
                    )}
                  </div>

                  {/* Classical Interpretation */}
                  {phonetics.has_conjunct && (
                    <div className="border border-outline-variant rounded-lg p-4 opacity-70">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="font-medium">Classical Interpretation</h4>
                        <span className="px-2 py-1 bg-surface-variant text-on-surface-variant text-xs rounded-full">
                          Alternate
                        </span>
                      </div>
                      <div className="grid grid-cols-3 gap-3 text-center">
                        <div>
                          <div className="text-xl font-bold">
                            {phonetics.classical.syllable.toUpperCase()}
                          </div>
                          <div className="text-xs text-on-surface-variant">Syllable</div>
                        </div>
                        <div>
                          <div className="text-base font-semibold">
                            {phonetics.classical.nakshatras[0] || '-'}
                          </div>
                          <div className="text-xs text-on-surface-variant">Nakshatra</div>
                        </div>
                        <div>
                          <div className="text-base font-semibold">
                            {phonetics.classical.rashis[0] || '-'}
                          </div>
                          <div className="text-xs text-on-surface-variant">Rashi</div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Chart Analysis Results */}
            {chartAnalysis?.chart_analysis && (
              <div className="bg-surface-container rounded-xl overflow-hidden">
                <div className="bg-primary-container px-4 py-3">
                  <h3 className="font-semibold">Chart Correlation Analysis</h3>
                </div>

                <div className="p-4 space-y-4">
                  {/* Score */}
                  <div className="flex items-center justify-between">
                    <span className="text-on-surface-variant">Match Score</span>
                    <div className="flex items-center gap-2">
                      <div className="w-32 h-2 bg-surface-variant rounded-full overflow-hidden">
                        <div
                          className="h-full bg-primary rounded-full transition-all"
                          style={{ width: `${chartAnalysis.chart_analysis.total_score * 100}%` }}
                        />
                      </div>
                      <span className="font-semibold">
                        {Math.round(chartAnalysis.chart_analysis.total_score * 100)}%
                      </span>
                    </div>
                  </div>

                  {/* Interpretation */}
                  <p className="text-on-surface-variant">
                    {chartAnalysis.chart_analysis.interpretation}
                  </p>

                  {/* Matches */}
                  {chartAnalysis.chart_analysis.matches?.length > 0 && (
                    <div className="space-y-2">
                      <h4 className="font-medium text-sm">Signifier Matches:</h4>
                      {chartAnalysis.chart_analysis.matches.map((match, i) => (
                        <div
                          key={i}
                          className="flex items-center justify-between p-3 bg-surface rounded-lg"
                        >
                          <div>
                            <div className="font-medium text-sm">
                              {match.signifier_type.replace(/_/g, ' ')}
                            </div>
                            <div className="text-xs text-on-surface-variant">
                              {match.planet} in {match.nakshatra}
                            </div>
                          </div>
                          <div className="text-right">
                            <div className="font-semibold text-primary">
                              {Math.round(match.match_score * 100)}%
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Feedback Section */}
                  {!feedbackSent && (
                    <div className="border-t border-outline-variant pt-4 mt-4">
                      <p className="text-sm text-on-surface-variant mb-3">
                        Does this analysis match reality?
                      </p>
                      <div className="flex gap-2">
                        <button
                          onClick={() => submitFeedback(true)}
                          className="flex-1 py-2 bg-tertiary-container text-on-tertiary-container rounded-lg text-sm font-medium"
                        >
                          Yes, Accurate
                        </button>
                        <button
                          onClick={() => submitFeedback(false)}
                          className="flex-1 py-2 bg-surface-variant text-on-surface-variant rounded-lg text-sm font-medium"
                        >
                          Not Quite
                        </button>
                      </div>
                    </div>
                  )}

                  {feedbackSent && (
                    <div className="bg-tertiary-container/50 p-3 rounded-lg text-center text-sm">
                      Thank you! Your feedback helps improve our analysis.
                    </div>
                  )}
                </div>
              </div>
            )}

            {!chartDigest && phonetics && (
              <div className="bg-secondary-container/50 p-4 rounded-xl text-center">
                <p className="text-sm text-on-surface-variant mb-2">
                  Generate a birth chart to see full signifier analysis
                </p>
                <button
                  onClick={() => navigate('/birth')}
                  className="px-4 py-2 bg-secondary text-on-secondary rounded-lg text-sm font-medium"
                >
                  Enter Birth Data
                </button>
              </div>
            )}
          </>
        )}

        {/* Family Names Tab */}
        {activeTab === 'family' && (
          <>
            <div className="bg-surface-container rounded-xl p-4 space-y-4">
              <p className="text-sm text-on-surface-variant">
                Analyze how family members' names correlate with chart signifiers.
              </p>

              {Object.entries(familyNames).map(([rel, val]) => (
                <div key={rel}>
                  <label className="block text-sm font-medium text-on-surface-variant mb-1 capitalize">
                    {rel}'s Name
                  </label>
                  <input
                    type="text"
                    value={val}
                    onChange={(e) => setFamilyNames(prev => ({ ...prev, [rel]: e.target.value }))}
                    placeholder={`Enter ${rel}'s name`}
                    className="w-full px-4 py-2 rounded-lg border border-outline-variant bg-surface"
                  />
                </div>
              ))}

              <button
                onClick={analyzeFamily}
                disabled={loading || !chartDigest}
                className="w-full py-3 bg-primary text-on-primary rounded-lg font-medium disabled:opacity-50"
              >
                {loading ? 'Analyzing...' : 'Analyze Family Names'}
              </button>

              {!chartDigest && (
                <p className="text-sm text-center text-on-surface-variant">
                  Please generate a birth chart first
                </p>
              )}
            </div>

            {error && (
              <div className="bg-error-container text-on-error-container p-4 rounded-xl">
                {error}
              </div>
            )}

            {familyAnalysis && (
              <div className="space-y-3">
                {/* Summary */}
                <div className="bg-primary-container/50 p-4 rounded-xl">
                  <div className="grid grid-cols-3 gap-4 text-center">
                    <div>
                      <div className="text-2xl font-bold text-primary">
                        {familyAnalysis.summary.strong_matches}
                      </div>
                      <div className="text-xs">Strong</div>
                    </div>
                    <div>
                      <div className="text-2xl font-bold">
                        {familyAnalysis.summary.moderate_matches}
                      </div>
                      <div className="text-xs">Moderate</div>
                    </div>
                    <div>
                      <div className="text-2xl font-bold text-on-surface-variant">
                        {familyAnalysis.summary.weak_matches}
                      </div>
                      <div className="text-xs">Weak</div>
                    </div>
                  </div>
                </div>

                {/* Individual Results */}
                {Object.entries(familyAnalysis.family_analysis).map(([rel, analysis]) => (
                  <div key={rel} className="bg-surface-container rounded-xl p-4">
                    <div className="flex items-center justify-between mb-2">
                      <div>
                        <span className="font-medium capitalize">{rel}</span>
                        <span className="text-on-surface-variant"> - {analysis.name}</span>
                      </div>
                      <div className={`px-2 py-1 rounded-full text-xs font-medium ${
                        analysis.score >= 0.7
                          ? 'bg-tertiary-container text-on-tertiary-container'
                          : analysis.score >= 0.4
                          ? 'bg-secondary-container text-on-secondary-container'
                          : 'bg-surface-variant text-on-surface-variant'
                      }`}>
                        {Math.round(analysis.score * 100)}%
                      </div>
                    </div>
                    <div className="text-sm text-on-surface-variant">
                      <span className="font-medium">{analysis.syllable}</span>
                      {' → '}
                      {analysis.nakshatras.join(', ') || 'Unknown'}
                      {' → '}
                      <span className="text-tertiary font-medium">
                        {analysis.rashis.join(', ') || 'Unknown'}
                      </span>
                    </div>
                    <p className="text-xs text-on-surface-variant mt-1">
                      {analysis.interpretation}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </>
        )}

        {/* How It Works Tab */}
        {activeTab === 'learn' && (
          <div className="space-y-4">
            <div className="bg-surface-container rounded-xl p-4">
              <h3 className="font-semibold mb-3">Sanskrit Conjunct Consonants</h3>
              <p className="text-sm text-on-surface-variant mb-4">
                In traditional Indian naming, conjunct consonants like "Pra", "Kri", "Shri"
                have a <strong>dominant second consonant</strong>. This affects which
                nakshatra/rashi the name correlates with.
              </p>

              <div className="bg-tertiary-container/30 p-4 rounded-lg">
                <div className="text-center mb-3">
                  <span className="text-3xl font-bold">Praveen</span>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="text-center p-3 bg-primary-container/50 rounded-lg">
                    <div className="text-xs text-on-surface-variant mb-1">Dominant (Correct)</div>
                    <div className="font-semibold">Pr → Ra</div>
                    <div className="text-tertiary font-bold">Libra</div>
                  </div>
                  <div className="text-center p-3 bg-surface-variant/50 rounded-lg opacity-60">
                    <div className="text-xs text-on-surface-variant mb-1">Classical</div>
                    <div className="font-semibold">P → Pa</div>
                    <div>Virgo</div>
                  </div>
                </div>
              </div>
            </div>

            {conjuncts && (
              <div className="bg-surface-container rounded-xl p-4">
                <h3 className="font-semibold mb-3">Common Conjuncts</h3>
                <div className="grid grid-cols-2 gap-2">
                  {Object.entries(conjuncts.dominant_sound_conjuncts)
                    .filter(([_, info]) => info.example)
                    .slice(0, 10)
                    .map(([conj, info]) => (
                      <div key={conj} className="p-2 bg-surface rounded-lg text-sm">
                        <span className="font-mono font-bold">{conj}</span>
                        <span className="text-on-surface-variant"> → </span>
                        <span className="text-primary font-medium">{info.dominant_sound}</span>
                        <div className="text-xs text-on-surface-variant truncate">
                          {info.example}
                        </div>
                      </div>
                    ))
                  }
                </div>
              </div>
            )}

            <div className="bg-surface-container rounded-xl p-4">
              <h3 className="font-semibold mb-3">Multi-Signifier Analysis</h3>
              <p className="text-sm text-on-surface-variant mb-3">
                Names don't just correlate with Moon nakshatra. We check multiple signifiers:
              </p>
              <ul className="space-y-2 text-sm">
                {[
                  { icon: '🏠', text: 'House lord nakshatra (e.g., 4th lord for mother)' },
                  { icon: '🪐', text: 'Natural karaka position (Moon for mother, Sun for father)' },
                  { icon: '📍', text: 'Planets placed in the house' },
                  { icon: '👁️', text: 'Planets aspecting the house' },
                  { icon: '☀️', text: 'Combustion effects (Sun\'s influence)' },
                  { icon: '📊', text: 'Navamsa positions' }
                ].map((item, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <span>{item.icon}</span>
                    <span className="text-on-surface-variant">{item.text}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="bg-secondary-container/50 p-4 rounded-xl">
              <h3 className="font-semibold mb-2">Learning System</h3>
              <p className="text-sm text-on-surface-variant">
                When you provide feedback on name analysis accuracy, the system learns
                which interpretations and signifier types work best. Over time, this
                improves predictions for everyone.
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
