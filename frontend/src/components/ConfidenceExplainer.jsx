import { useState, useEffect } from 'react'
import { getConfidenceTiers, getModifyingLordsInfo } from '../lib/api'

/**
 * ConfidenceExplainer
 *
 * Component to explain confidence tiers and how predictions are rated.
 * Shows the 5-tier system and modifying lords explanation.
 *
 * Usage:
 *   <ConfidenceExplainer confidence={0.85} breakdown={{ rules: 0.9, ml: 0.8, nadi: 0.85, timing: 0.85 }} />
 *   <ConfidenceExplainer showTiers />
 */
export default function ConfidenceExplainer({
  confidence = null,
  breakdown = null,
  showTiers = false,
  showModifyingLords = false,
  compact = false
}) {
  const [tiers, setTiers] = useState(null)
  const [modifyingLords, setModifyingLords] = useState(null)
  const [expanded, setExpanded] = useState(false)

  useEffect(() => {
    if (showTiers) {
      getConfidenceTiers().then(data => setTiers(data.tiers)).catch(console.error)
    }
    if (showModifyingLords) {
      getModifyingLordsInfo().then(setModifyingLords).catch(console.error)
    }
  }, [showTiers, showModifyingLords])

  const getTierForConfidence = (conf) => {
    if (conf >= 0.90) return { tier: 1, name: 'BPHS Direct', color: 'text-emerald-600' }
    if (conf >= 0.80) return { tier: 2, name: 'BPHS Derived', color: 'text-green-600' }
    if (conf >= 0.70) return { tier: 3, name: 'Secondary Text', color: 'text-blue-600' }
    if (conf >= 0.60) return { tier: 4, name: 'Nadi Validated', color: 'text-amber-600' }
    return { tier: 5, name: 'Empirical', color: 'text-orange-600' }
  }

  const getConfidenceColor = (conf) => {
    if (conf >= 0.80) return 'bg-emerald-500'
    if (conf >= 0.60) return 'bg-amber-500'
    return 'bg-orange-500'
  }

  // Compact confidence display with expandable details
  if (compact && confidence !== null) {
    const tierInfo = getTierForConfidence(confidence)

    return (
      <div className="inline-block">
        <button
          onClick={() => setExpanded(!expanded)}
          className="flex items-center gap-2 px-2 py-1 bg-surface-container rounded-lg hover:bg-surface-container-high transition-colors"
        >
          <div className="w-8 h-2 bg-surface-variant rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full ${getConfidenceColor(confidence)}`}
              style={{ width: `${confidence * 100}%` }}
            />
          </div>
          <span className="text-sm font-medium">{Math.round(confidence * 100)}%</span>
          <svg
            className={`w-4 h-4 transition-transform ${expanded ? 'rotate-180' : ''}`}
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </button>

        {expanded && (
          <div className="absolute mt-2 p-4 bg-surface-container rounded-xl shadow-lg z-50 w-72">
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Confidence Tier</span>
                <span className={`text-sm font-semibold ${tierInfo.color}`}>
                  Tier {tierInfo.tier}: {tierInfo.name}
                </span>
              </div>

              {breakdown && (
                <div className="space-y-2">
                  <div className="text-xs text-on-surface-variant font-medium">Breakdown:</div>
                  {[
                    { key: 'rules', label: 'Classical Rules', icon: '📜' },
                    { key: 'ml', label: 'ML Model', icon: '🤖' },
                    { key: 'nadi', label: 'Nadi Match', icon: '🔮' },
                    { key: 'timing', label: 'Timing Layer', icon: '⏰' }
                  ].map(({ key, label, icon }) => (
                    breakdown[key] !== undefined && (
                      <div key={key} className="flex items-center gap-2">
                        <span className="text-sm">{icon}</span>
                        <span className="text-xs flex-1">{label}</span>
                        <div className="w-16 h-1.5 bg-surface-variant rounded-full overflow-hidden">
                          <div
                            className={`h-full rounded-full ${getConfidenceColor(breakdown[key])}`}
                            style={{ width: `${breakdown[key] * 100}%` }}
                          />
                        </div>
                        <span className="text-xs font-mono w-8">
                          {Math.round(breakdown[key] * 100)}%
                        </span>
                      </div>
                    )
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    )
  }

  // Full confidence breakdown display
  if (confidence !== null && breakdown) {
    const tierInfo = getTierForConfidence(confidence)

    return (
      <div className="bg-surface-container rounded-xl p-4 space-y-4">
        {/* Main Score */}
        <div className="flex items-center justify-between">
          <div>
            <span className="text-sm text-on-surface-variant">Overall Confidence</span>
            <div className="flex items-center gap-2 mt-1">
              <span className="text-3xl font-bold">{Math.round(confidence * 100)}%</span>
              <span className={`text-sm font-medium ${tierInfo.color}`}>
                Tier {tierInfo.tier}
              </span>
            </div>
          </div>
          <div className="w-16 h-16 relative">
            <svg className="w-full h-full -rotate-90">
              <circle
                cx="32"
                cy="32"
                r="28"
                fill="none"
                stroke="currentColor"
                strokeWidth="6"
                className="text-surface-variant"
              />
              <circle
                cx="32"
                cy="32"
                r="28"
                fill="none"
                stroke="currentColor"
                strokeWidth="6"
                strokeDasharray={`${confidence * 176} 176`}
                className={confidence >= 0.7 ? 'text-emerald-500' : confidence >= 0.5 ? 'text-amber-500' : 'text-orange-500'}
              />
            </svg>
          </div>
        </div>

        {/* Layer Breakdown */}
        <div className="grid grid-cols-2 gap-3">
          {[
            { key: 'rules', label: 'Classical Rules', icon: '📜', desc: 'BPHS & traditional texts' },
            { key: 'ml', label: 'ML Model', icon: '🤖', desc: 'Pattern learning' },
            { key: 'nadi', label: 'Nadi Match', icon: '🔮', desc: 'Similar chart cases' },
            { key: 'timing', label: 'Timing Layer', icon: '⏰', desc: 'Dasha & transit' }
          ].map(({ key, label, icon, desc }) => (
            breakdown[key] !== undefined && (
              <div key={key} className="p-3 bg-surface rounded-lg">
                <div className="flex items-center gap-2 mb-1">
                  <span>{icon}</span>
                  <span className="text-sm font-medium">{label}</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="flex-1 h-2 bg-surface-variant rounded-full overflow-hidden">
                    <div
                      className={`h-full rounded-full ${getConfidenceColor(breakdown[key])}`}
                      style={{ width: `${breakdown[key] * 100}%` }}
                    />
                  </div>
                  <span className="text-sm font-semibold">
                    {Math.round(breakdown[key] * 100)}%
                  </span>
                </div>
                <div className="text-xs text-on-surface-variant mt-1">{desc}</div>
              </div>
            )
          ))}
        </div>
      </div>
    )
  }

  // Tier explanation display
  if (showTiers && tiers) {
    return (
      <div className="bg-surface-container rounded-xl overflow-hidden">
        <div className="bg-primary-container px-4 py-3">
          <h3 className="font-semibold">Confidence Tier System</h3>
          <p className="text-sm opacity-80">How predictions are rated for reliability</p>
        </div>

        <div className="p-4 space-y-3">
          {Object.entries(tiers).map(([tierNum, config]) => (
            <div
              key={tierNum}
              className="p-3 border border-outline-variant/30 rounded-lg"
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <span className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${
                    parseInt(tierNum) === 1 ? 'bg-emerald-100 text-emerald-700' :
                    parseInt(tierNum) === 2 ? 'bg-green-100 text-green-700' :
                    parseInt(tierNum) === 3 ? 'bg-blue-100 text-blue-700' :
                    parseInt(tierNum) === 4 ? 'bg-amber-100 text-amber-700' :
                    'bg-orange-100 text-orange-700'
                  }`}>
                    {tierNum}
                  </span>
                  <span className="font-medium">{config.name}</span>
                </div>
                <span className="text-sm font-semibold">
                  {Math.round(config.base_confidence * 100)}%
                </span>
              </div>
              <p className="text-sm text-on-surface-variant">{config.description}</p>
              {config.typical_sources && (
                <div className="mt-2 flex flex-wrap gap-1">
                  {config.typical_sources.slice(0, 3).map((source, i) => (
                    <span
                      key={i}
                      className="px-2 py-0.5 bg-surface-variant rounded text-xs"
                    >
                      {source}
                    </span>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    )
  }

  // Modifying lords explanation
  if (showModifyingLords && modifyingLords) {
    return (
      <div className="bg-surface-container rounded-xl overflow-hidden">
        <div className="bg-secondary-container px-4 py-3">
          <h3 className="font-semibold">Modifying Dasha Lords</h3>
          <p className="text-sm opacity-80">Planets that affect timing, not blocking</p>
        </div>

        <div className="p-4 space-y-4">
          <div className="flex gap-3">
            {modifyingLords.modifying_lords.map(lord => (
              <span
                key={lord}
                className="px-3 py-1 bg-amber-100 text-amber-800 rounded-full font-medium"
              >
                {lord}
              </span>
            ))}
          </div>

          {Object.entries(modifyingLords.explanation).map(([lord, text]) => (
            <div key={lord} className="p-3 bg-surface rounded-lg">
              <h4 className="font-medium mb-1">{lord}</h4>
              <p className="text-sm text-on-surface-variant">{text}</p>
            </div>
          ))}

          <div className="border-t border-outline-variant pt-4">
            <h4 className="font-medium mb-2 text-sm">Scoring Impact</h4>
            <div className="space-y-2">
              {Object.entries(modifyingLords.scoring).map(([type, desc]) => (
                <div key={type} className="flex items-center justify-between text-sm">
                  <span className="text-on-surface-variant">{type.replace(/_/g, ' ')}</span>
                  <span className="font-mono text-xs">{desc.split(' - ')[0]}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    )
  }

  return null
}

/**
 * ConfidenceBadge - Small inline confidence indicator
 */
export function ConfidenceBadge({ confidence, size = 'md' }) {
  const getColor = (conf) => {
    if (conf >= 0.80) return 'bg-emerald-500 text-white'
    if (conf >= 0.60) return 'bg-amber-500 text-white'
    return 'bg-orange-500 text-white'
  }

  const sizeClasses = {
    sm: 'text-xs px-1.5 py-0.5',
    md: 'text-sm px-2 py-1',
    lg: 'text-base px-3 py-1.5'
  }

  return (
    <span className={`rounded-full font-semibold ${getColor(confidence)} ${sizeClasses[size]}`}>
      {Math.round(confidence * 100)}%
    </span>
  )
}

/**
 * ConfidenceBar - Horizontal confidence bar
 */
export function ConfidenceBar({ confidence, showLabel = true, height = 'h-2' }) {
  const getColor = (conf) => {
    if (conf >= 0.80) return 'bg-emerald-500'
    if (conf >= 0.60) return 'bg-amber-500'
    return 'bg-orange-500'
  }

  return (
    <div className="flex items-center gap-2">
      <div className={`flex-1 ${height} bg-surface-variant rounded-full overflow-hidden`}>
        <div
          className={`h-full rounded-full transition-all ${getColor(confidence)}`}
          style={{ width: `${confidence * 100}%` }}
        />
      </div>
      {showLabel && (
        <span className="text-sm font-semibold min-w-[3rem] text-right">
          {Math.round(confidence * 100)}%
        </span>
      )}
    </div>
  )
}
