/**
 * Temporal Chapter Card Component
 * ================================
 *
 * Displays a horoscope chapter with Past/Present/Future temporal sections.
 * Shows MD-AD-PAD dasha context, confidence meter, and expandable content.
 */

import React, { useState } from 'react';

/**
 * Confidence Meter - Visual confidence indicator
 */
export function ConfidenceMeter({ confidence, size = 'sm' }) {
  const percent = Math.round(confidence * 100);
  const color = percent >= 70 ? 'green' : percent >= 50 ? 'yellow' : 'orange';

  const colorClasses = {
    green: 'bg-green-500',
    yellow: 'bg-yellow-500',
    orange: 'bg-orange-500'
  };

  return (
    <div className={`flex items-center space-x-2 ${size === 'lg' ? 'w-32' : 'w-20'}`}>
      <div className="flex-1 h-2 bg-gray-700 rounded-full overflow-hidden">
        <div
          className={`h-full ${colorClasses[color]} transition-all duration-300`}
          style={{ width: `${percent}%` }}
        />
      </div>
      <span className={`text-xs font-medium ${color === 'green' ? 'text-green-400' : color === 'yellow' ? 'text-yellow-400' : 'text-orange-400'}`}>
        {percent}%
      </span>
    </div>
  );
}

/**
 * Dasha Badge - Shows MD-AD-PAD with remaining time
 */
export function DashaBadge({ dashaContext }) {
  if (!dashaContext) return null;

  const { mahadasha, antardasha, pratyantardasha, md_remaining_years } = dashaContext;

  return (
    <div className="inline-flex items-center space-x-1 px-3 py-1 bg-gray-800 rounded-full text-sm border border-gray-700">
      <span className="text-orange-400 font-medium">{mahadasha}</span>
      <span className="text-gray-500">-</span>
      <span className="text-yellow-400">{antardasha}</span>
      {pratyantardasha && (
        <>
          <span className="text-gray-500">-</span>
          <span className="text-green-400">{pratyantardasha}</span>
        </>
      )}
      {md_remaining_years && (
        <span className="text-gray-500 text-xs ml-2">
          ({md_remaining_years.toFixed(1)}y)
        </span>
      )}
    </div>
  );
}

/**
 * Temporal Section - Past, Present, or Future section display
 */
function TemporalSection({ type, data, expanded }) {
  if (!data) return null;

  const config = {
    past: {
      icon: '📜',
      color: 'blue',
      bgClass: 'bg-blue-900/20 border-blue-800/50',
      headerClass: 'text-blue-400'
    },
    present: {
      icon: '⚡',
      color: 'orange',
      bgClass: 'bg-orange-900/20 border-orange-800/50',
      headerClass: 'text-orange-400'
    },
    future: {
      icon: '🔮',
      color: 'purple',
      bgClass: 'bg-purple-900/20 border-purple-800/50',
      headerClass: 'text-purple-400'
    }
  };

  const { icon, bgClass, headerClass } = config[type] || config.present;

  return (
    <div className={`p-4 rounded-lg border ${bgClass} ${expanded ? '' : 'hidden'}`}>
      <h4 className={`font-medium ${headerClass} mb-2 flex items-center`}>
        <span className="mr-2">{icon}</span>
        {data.title || type.charAt(0).toUpperCase() + type.slice(1)}
      </h4>
      <p className="text-gray-300 text-sm whitespace-pre-wrap">
        {data.content}
      </p>
    </div>
  );
}

/**
 * Nature Badge - Shows positive/negative/neutral nature
 */
export function NatureBadge({ nature }) {
  const config = {
    positive: { class: 'bg-green-900/50 text-green-400 border-green-800', icon: '↑' },
    negative: { class: 'bg-red-900/50 text-red-400 border-red-800', icon: '↓' },
    neutral: { class: 'bg-gray-800 text-gray-400 border-gray-700', icon: '→' },
    mixed: { class: 'bg-yellow-900/50 text-yellow-400 border-yellow-800', icon: '↔' }
  };

  const { class: cls, icon } = config[nature] || config.neutral;

  return (
    <span className={`px-2 py-0.5 rounded text-xs border ${cls}`}>
      {icon} {nature}
    </span>
  );
}

/**
 * Main Temporal Chapter Card Component
 */
export function TemporalChapterCard({ chapter, defaultExpanded = false }) {
  const [expanded, setExpanded] = useState(defaultExpanded);
  const [activeTab, setActiveTab] = useState('present');

  const {
    number,
    title,
    topic,
    content,
    past,
    present,
    future,
    key_points,
    confidence,
    nature,
    rules_applied,
    dasha_context
  } = chapter;

  const hasTemporal = past || present || future;

  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 overflow-hidden">
      {/* Header */}
      <div
        className="p-4 cursor-pointer hover:bg-gray-750 transition-colors"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center space-x-3">
              <span className="text-gray-500 text-sm">#{number}</span>
              <h3 className="font-semibold text-white">{title}</h3>
              <NatureBadge nature={nature} />
            </div>
            <div className="mt-2 flex items-center space-x-4">
              {dasha_context && <DashaBadge dashaContext={dasha_context} />}
              <ConfidenceMeter confidence={confidence || 0.7} />
              <span className="text-xs text-gray-500">
                {rules_applied} rules
              </span>
            </div>
          </div>
          <button
            className="text-gray-400 hover:text-white ml-4"
            onClick={(e) => {
              e.stopPropagation();
              setExpanded(!expanded);
            }}
          >
            {expanded ? '▲' : '▼'}
          </button>
        </div>
      </div>

      {/* Expanded Content */}
      {expanded && (
        <div className="border-t border-gray-700 p-4 space-y-4">
          {/* Temporal Tabs */}
          {hasTemporal && (
            <div className="flex space-x-2 border-b border-gray-700 pb-2">
              {past && (
                <button
                  onClick={() => setActiveTab('past')}
                  className={`px-4 py-2 rounded-t-lg text-sm ${
                    activeTab === 'past'
                      ? 'bg-blue-900/30 text-blue-400 border-b-2 border-blue-500'
                      : 'text-gray-400 hover:text-gray-200'
                  }`}
                >
                  📜 Past
                </button>
              )}
              {present && (
                <button
                  onClick={() => setActiveTab('present')}
                  className={`px-4 py-2 rounded-t-lg text-sm ${
                    activeTab === 'present'
                      ? 'bg-orange-900/30 text-orange-400 border-b-2 border-orange-500'
                      : 'text-gray-400 hover:text-gray-200'
                  }`}
                >
                  ⚡ Present
                </button>
              )}
              {future && (
                <button
                  onClick={() => setActiveTab('future')}
                  className={`px-4 py-2 rounded-t-lg text-sm ${
                    activeTab === 'future'
                      ? 'bg-purple-900/30 text-purple-400 border-b-2 border-purple-500'
                      : 'text-gray-400 hover:text-gray-200'
                  }`}
                >
                  🔮 Future
                </button>
              )}
            </div>
          )}

          {/* Temporal Sections */}
          {hasTemporal && (
            <div>
              <TemporalSection type="past" data={past} expanded={activeTab === 'past'} />
              <TemporalSection type="present" data={present} expanded={activeTab === 'present'} />
              <TemporalSection type="future" data={future} expanded={activeTab === 'future'} />
            </div>
          )}

          {/* Main Content (if no temporal sections) */}
          {!hasTemporal && content && (
            <p className="text-gray-300 text-sm whitespace-pre-wrap">
              {content}
            </p>
          )}

          {/* Key Points */}
          {key_points && key_points.length > 0 && (
            <div className="mt-4 pt-4 border-t border-gray-700">
              <h4 className="text-sm font-medium text-gray-400 mb-2">Key Points</h4>
              <ul className="space-y-1">
                {key_points.map((point, idx) => (
                  <li key={idx} className="text-sm text-gray-300 flex items-start">
                    <span className="text-orange-400 mr-2">•</span>
                    {point}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

/**
 * Element Balance Chart - Visualizes Tattva element distribution
 */
export function ElementBalanceChart({ distribution }) {
  if (!distribution) return null;

  const elements = [
    { key: 'fire', name: 'Agni (Fire)', color: 'bg-red-500', icon: '🔥' },
    { key: 'earth', name: 'Prithvi (Earth)', color: 'bg-amber-600', icon: '🌍' },
    { key: 'air', name: 'Vayu (Air)', color: 'bg-cyan-400', icon: '💨' },
    { key: 'water', name: 'Jal (Water)', color: 'bg-blue-500', icon: '💧' },
    { key: 'ether', name: 'Akasha (Ether)', color: 'bg-purple-500', icon: '✨' }
  ];

  // Normalize keys
  const normalized = {};
  Object.entries(distribution).forEach(([key, value]) => {
    const normalizedKey = key.toLowerCase().replace('prithvi', 'earth')
      .replace('jal', 'water').replace('agni', 'fire')
      .replace('vayu', 'air').replace('akasha', 'ether');
    normalized[normalizedKey] = value;
  });

  return (
    <div className="space-y-3">
      {elements.map(({ key, name, color, icon }) => {
        const value = normalized[key] || 0;
        const percent = Math.round(value * 100);

        return (
          <div key={key} className="flex items-center space-x-3">
            <span className="text-lg">{icon}</span>
            <span className="w-24 text-sm text-gray-400">{name.split('(')[0]}</span>
            <div className="flex-1 h-3 bg-gray-700 rounded-full overflow-hidden">
              <div
                className={`h-full ${color} transition-all duration-500`}
                style={{ width: `${percent}%` }}
              />
            </div>
            <span className="text-sm text-gray-300 w-12 text-right">{percent}%</span>
          </div>
        );
      })}
    </div>
  );
}

/**
 * Dosha Balance Display
 */
export function DoshaBalance({ doshaData }) {
  if (!doshaData) return null;

  const doshas = [
    { key: 'vata', name: 'Vata', color: 'text-cyan-400', desc: 'Air + Ether' },
    { key: 'pitta', name: 'Pitta', color: 'text-orange-400', desc: 'Fire + Water' },
    { key: 'kapha', name: 'Kapha', color: 'text-green-400', desc: 'Earth + Water' }
  ];

  return (
    <div className="grid grid-cols-3 gap-4">
      {doshas.map(({ key, name, color, desc }) => {
        const status = doshaData[key] || doshaData[name.toLowerCase()] || 'balanced';

        return (
          <div key={key} className="text-center p-3 bg-gray-800/50 rounded-lg">
            <h4 className={`font-medium ${color}`}>{name}</h4>
            <p className="text-xs text-gray-500 mb-2">{desc}</p>
            <span className={`text-sm ${
              status === 'excess' ? 'text-red-400' :
              status === 'deficient' ? 'text-yellow-400' : 'text-green-400'
            }`}>
              {status}
            </span>
          </div>
        );
      })}
    </div>
  );
}

/**
 * Name Analysis Display
 */
export function NameAnalysisCard({ nameAnalysis }) {
  if (!nameAnalysis) return null;

  const { native, family } = nameAnalysis;

  return (
    <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
      <h3 className="text-lg font-medium mb-4 flex items-center">
        <span className="mr-2">📛</span>
        Name-Nakshatra Analysis
      </h3>

      {/* Native name */}
      {native && (
        <div className="mb-4 p-4 bg-gray-750 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-gray-400">Native:</span>
              <span className="ml-2 text-white font-medium">{native.name}</span>
            </div>
            <span className={`px-3 py-1 rounded-full text-sm ${
              native.matches
                ? 'bg-green-900/50 text-green-400'
                : 'bg-orange-900/50 text-orange-400'
            }`}>
              {native.matches ? '✓ Matches' : '⚡ Alternate'}
            </span>
          </div>
          {native.expected_nakshatra && (
            <p className="text-sm text-gray-400 mt-2">
              Moon Nakshatra: {native.expected_nakshatra}
              {native.expected_syllables?.length > 0 && (
                <span className="ml-2">
                  (syllables: {native.expected_syllables.join(', ')})
                </span>
              )}
            </p>
          )}
        </div>
      )}

      {/* Family names */}
      {family && Object.keys(family).length > 0 && (
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-400">Family Correlations</h4>
          {Object.entries(family).map(([relation, data]) => {
            if (!data) return null;
            return (
              <div key={relation} className="flex items-center justify-between p-2 bg-gray-750/50 rounded">
                <span className="text-gray-400 capitalize">{relation}:</span>
                <span className="text-white">{data.name}</span>
                <span className={`text-sm ${
                  data.match_status === 'matches' ? 'text-green-400' : 'text-gray-400'
                }`}>
                  {data.match_status}
                </span>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export default TemporalChapterCard;
