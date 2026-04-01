/**
 * Forecast Timeline Component
 * ===========================
 *
 * Visual timeline showing prediction windows over multiple years
 * with interactive filtering and details.
 */

import React, { useState, useRef } from 'react';

const CATEGORY_COLORS = {
  career: { bg: 'bg-blue-500', border: 'border-blue-500', text: 'text-blue-400' },
  relationship: { bg: 'bg-pink-500', border: 'border-pink-500', text: 'text-pink-400' },
  health: { bg: 'bg-green-500', border: 'border-green-500', text: 'text-green-400' },
  finance: { bg: 'bg-yellow-500', border: 'border-yellow-500', text: 'text-yellow-400' },
  education: { bg: 'bg-purple-500', border: 'border-purple-500', text: 'text-purple-400' },
  spiritual: { bg: 'bg-indigo-500', border: 'border-indigo-500', text: 'text-indigo-400' },
  overall: { bg: 'bg-gray-500', border: 'border-gray-500', text: 'text-gray-400' },
};

const CATEGORY_ICONS = {
  career: '💼',
  relationship: '💕',
  health: '🏥',
  finance: '💰',
  education: '📚',
  spiritual: '🧘',
  overall: '🔮',
};

function getScoreColor(score) {
  if (score >= 0.8) return 'bg-green-500';
  if (score >= 0.6) return 'bg-yellow-500';
  if (score >= 0.4) return 'bg-orange-500';
  return 'bg-red-500';
}

function getScoreLabel(score) {
  if (score >= 0.8) return 'Excellent';
  if (score >= 0.6) return 'Good';
  if (score >= 0.4) return 'Moderate';
  return 'Challenging';
}

export function TimelineWindow({
  window,
  onClick,
  isSelected,
}) {
  const score = window.overall_score || 0.5;
  const scorePercent = Math.round(score * 100);

  return (
    <button
      onClick={() => onClick?.(window)}
      className={`
        flex-shrink-0 w-48 p-3 rounded-xl border-2 transition-all
        ${isSelected
          ? 'border-indigo-500 bg-indigo-900/30'
          : 'border-gray-700 bg-gray-800/50 hover:border-gray-600'
        }
      `}
    >
      {/* Dasha Info */}
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-medium text-indigo-400">
          {window.mahadasha_lord}/{window.antardasha_lord}
        </span>
        <span className="text-xs text-gray-500">
          {window.duration_months}mo
        </span>
      </div>

      {/* Date Range */}
      <div className="text-sm text-gray-300 mb-2">
        {new Date(window.start_date).toLocaleDateString('en-US', { month: 'short', year: '2-digit' })}
        {' - '}
        {new Date(window.end_date).toLocaleDateString('en-US', { month: 'short', year: '2-digit' })}
      </div>

      {/* Score Bar */}
      <div className="mb-2">
        <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
          <div
            className={`h-full ${getScoreColor(score)} transition-all`}
            style={{ width: `${scorePercent}%` }}
          />
        </div>
      </div>

      {/* Score & Label */}
      <div className="flex items-center justify-between">
        <span className="text-lg font-bold text-white">{scorePercent}%</span>
        <span className={`text-xs ${score >= 0.6 ? 'text-green-400' : 'text-orange-400'}`}>
          {getScoreLabel(score)}
        </span>
      </div>
    </button>
  );
}

export function CategoryFilter({ categories, activeCategory, onChange }) {
  return (
    <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-hide">
      <button
        onClick={() => onChange('all')}
        className={`
          px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-colors
          ${activeCategory === 'all'
            ? 'bg-indigo-600 text-white'
            : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
          }
        `}
      >
        All
      </button>
      {categories.map((cat) => {
        const colors = CATEGORY_COLORS[cat] || CATEGORY_COLORS.overall;
        const icon = CATEGORY_ICONS[cat] || '📊';

        return (
          <button
            key={cat}
            onClick={() => onChange(cat)}
            className={`
              px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-colors
              flex items-center gap-2
              ${activeCategory === cat
                ? `${colors.bg} text-white`
                : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }
            `}
          >
            <span>{icon}</span>
            <span className="capitalize">{cat}</span>
          </button>
        );
      })}
    </div>
  );
}

export function WindowDetail({ window, onTrack, onClose }) {
  if (!window) return null;

  const score = window.overall_score || 0.5;
  const scorePercent = Math.round(score * 100);

  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 overflow-hidden">
      {/* Header */}
      <div className="p-4 border-b border-gray-700 flex items-center justify-between">
        <div>
          <h3 className="font-semibold text-white">
            {new Date(window.start_date).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}
            {' - '}
            {new Date(window.end_date).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}
          </h3>
          <p className="text-sm text-indigo-400 mt-1">
            {window.mahadasha_lord} MD / {window.antardasha_lord} AD
          </p>
        </div>
        <button
          onClick={onClose}
          className="p-2 text-gray-400 hover:text-white transition-colors"
        >
          ✕
        </button>
      </div>

      {/* Score */}
      <div className="p-4 border-b border-gray-700">
        <div className="flex items-center justify-between mb-2">
          <span className="text-gray-400">Overall Score</span>
          <span className="text-2xl font-bold text-white">{scorePercent}%</span>
        </div>
        <div className="h-3 bg-gray-700 rounded-full overflow-hidden">
          <div
            className={`h-full ${getScoreColor(score)}`}
            style={{ width: `${scorePercent}%` }}
          />
        </div>
      </div>

      {/* Category Scores */}
      {window.category_scores && (
        <div className="p-4 border-b border-gray-700">
          <h4 className="text-sm font-medium text-gray-400 mb-3">Category Breakdown</h4>
          <div className="space-y-2">
            {Object.entries(window.category_scores).map(([cat, catScore]) => {
              const colors = CATEGORY_COLORS[cat] || CATEGORY_COLORS.overall;
              const icon = CATEGORY_ICONS[cat] || '📊';
              const percent = Math.round(catScore * 100);

              return (
                <div key={cat} className="flex items-center gap-3">
                  <span className="w-6 text-center">{icon}</span>
                  <span className="w-24 text-sm text-gray-300 capitalize">{cat}</span>
                  <div className="flex-1 h-2 bg-gray-700 rounded-full overflow-hidden">
                    <div
                      className={`h-full ${colors.bg}`}
                      style={{ width: `${percent}%` }}
                    />
                  </div>
                  <span className="w-12 text-right text-sm text-gray-400">{percent}%</span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Interpretation */}
      {window.transit_summary && (
        <div className="p-4 border-b border-gray-700">
          <h4 className="text-sm font-medium text-gray-400 mb-2">Transit Summary</h4>
          <p className="text-sm text-gray-300">{window.transit_summary}</p>
        </div>
      )}

      {/* Factors */}
      <div className="p-4 grid grid-cols-2 gap-4">
        {window.positive_factors && window.positive_factors.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-green-400 mb-2">Positive Factors</h4>
            <ul className="space-y-1">
              {window.positive_factors.map((factor, idx) => (
                <li key={idx} className="text-sm text-gray-300 flex items-start gap-2">
                  <span className="text-green-400 mt-0.5">✓</span>
                  <span>{factor}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
        {window.challenging_factors && window.challenging_factors.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-orange-400 mb-2">Challenges</h4>
            <ul className="space-y-1">
              {window.challenging_factors.map((factor, idx) => (
                <li key={idx} className="text-sm text-gray-400 flex items-start gap-2">
                  <span className="text-orange-400 mt-0.5">!</span>
                  <span>{factor}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="p-4 border-t border-gray-700">
        <button
          onClick={() => onTrack?.(window)}
          className="w-full py-3 bg-indigo-600 hover:bg-indigo-500 rounded-lg font-medium transition-colors"
        >
          Track This Period
        </button>
      </div>
    </div>
  );
}

export function ForecastTimeline({
  windows = [],
  categories = ['career', 'relationship', 'health', 'finance'],
  onWindowSelect,
  onTrackWindow,
}) {
  const [activeCategory, setActiveCategory] = useState('all');
  const [selectedWindow, setSelectedWindow] = useState(null);
  const scrollRef = useRef(null);

  const filteredWindows = activeCategory === 'all'
    ? windows
    : windows.filter(w => {
        const catScore = w.category_scores?.[activeCategory];
        return catScore !== undefined;
      });

  const handleWindowClick = (window) => {
    setSelectedWindow(window);
    onWindowSelect?.(window);
  };

  return (
    <div className="space-y-4">
      {/* Category Filter */}
      <CategoryFilter
        categories={categories}
        activeCategory={activeCategory}
        onChange={setActiveCategory}
      />

      {/* Timeline */}
      <div className="relative">
        {/* Year markers */}
        <div className="flex items-center gap-2 mb-2 px-2">
          {Array.from(new Set(windows.map(w => new Date(w.start_date).getFullYear()))).map(year => (
            <span key={year} className="text-xs text-gray-500 font-medium">
              {year}
            </span>
          ))}
        </div>

        {/* Scrollable windows */}
        <div
          ref={scrollRef}
          className="flex gap-3 overflow-x-auto pb-4 scrollbar-hide"
        >
          {filteredWindows.map((window, idx) => (
            <TimelineWindow
              key={idx}
              window={window}
              onClick={handleWindowClick}
              isSelected={selectedWindow === window}
            />
          ))}
        </div>
      </div>

      {/* Selected Window Detail */}
      {selectedWindow && (
        <WindowDetail
          window={selectedWindow}
          onTrack={onTrackWindow}
          onClose={() => setSelectedWindow(null)}
        />
      )}
    </div>
  );
}

export default ForecastTimeline;
