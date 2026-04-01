/**
 * Deep Matrix Score Card
 * ======================
 *
 * Displays ML-powered category scores with visual progress bars
 * and key factor breakdown.
 *
 * Uses Vedic Modernism design system with warm ochre/gold palette.
 */

import React, { useState } from 'react';

const CATEGORY_CONFIG = {
  career: { icon: '💼', color: 'primary', label: 'Career' },
  relationship: { icon: '💕', color: 'secondary', label: 'Relationship' },
  health: { icon: '🏥', color: 'tertiary', label: 'Health' },
  finance: { icon: '💰', color: 'gold', label: 'Finance' },
  education: { icon: '📚', color: 'primary-container', label: 'Education' },
  spiritual: { icon: '🧘', color: 'secondary', label: 'Spiritual' },
};

const COLOR_CLASSES = {
  primary: 'bg-primary',
  'primary-container': 'bg-primary-container',
  secondary: 'bg-secondary',
  gold: 'bg-secondary-container',
  tertiary: 'bg-tertiary',
};

export function CategoryScoreBar({ category, score, showLabel = true }) {
  const config = CATEGORY_CONFIG[category] || { icon: '📊', color: 'primary', label: category };
  const percentage = Math.round(score * 100);
  const colorClass = COLOR_CLASSES[config.color] || 'bg-primary';

  return (
    <div className="flex items-center gap-3">
      {showLabel && (
        <div className="flex items-center gap-2 w-32">
          <span className="text-lg">{config.icon}</span>
          <span className="text-sm text-on-surface-variant font-label">{config.label}</span>
        </div>
      )}
      <div className="flex-1 h-3 bg-surface-container rounded-full overflow-hidden">
        <div
          className={`h-full ${colorClass} transition-all duration-500 ease-out`}
          style={{ width: `${percentage}%` }}
        />
      </div>
      <span className="text-sm font-medium text-on-surface font-label w-12 text-right">
        {percentage}%
      </span>
    </div>
  );
}

export function DeepMatrixScoreCard({
  category,
  score,
  confidence,
  positiveFactors = [],
  challengingFactors = [],
  onViewDetails,
}) {
  const [expanded, setExpanded] = useState(false);
  const config = CATEGORY_CONFIG[category] || { icon: '📊', color: 'primary', label: category };
  const percentage = Math.round(score * 100);

  const getConfidenceLabel = (conf) => {
    if (conf >= 0.8) return { text: 'High', color: 'text-tertiary' };
    if (conf >= 0.6) return { text: 'Medium', color: 'text-secondary' };
    return { text: 'Low', color: 'text-primary' };
  };

  const confLabel = getConfidenceLabel(confidence);

  return (
    <div className="bg-surface-container-low rounded-xl p-4 border border-outline-variant/30 shadow-card">
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className="text-2xl">{config.icon}</span>
          <h3 className="font-semibold text-on-surface font-headline">{config.label.toUpperCase()} OUTLOOK</h3>
        </div>
        <span className={`text-sm font-label ${confLabel.color}`}>
          {confLabel.text} Confidence
        </span>
      </div>

      {/* Score Bar */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-1">
          <span className="text-sm text-on-surface-variant font-label">ML Score</span>
          <span className="text-lg font-bold text-on-surface font-headline">{percentage}/100</span>
        </div>
        <div className="h-4 bg-surface-container rounded-full overflow-hidden">
          <div
            className={`h-full ${COLOR_CLASSES[config.color]} transition-all duration-700 ease-out`}
            style={{ width: `${percentage}%` }}
          />
        </div>
      </div>

      {/* Factors Preview */}
      <div className="space-y-2 mb-3">
        {positiveFactors.slice(0, 2).map((factor, idx) => (
          <div key={idx} className="flex items-center gap-2 text-sm">
            <span className="text-tertiary">+</span>
            <span className="text-on-surface font-body">{factor}</span>
          </div>
        ))}
        {challengingFactors.slice(0, 1).map((factor, idx) => (
          <div key={idx} className="flex items-center gap-2 text-sm">
            <span className="text-primary">!</span>
            <span className="text-on-surface-variant font-body">{factor}</span>
          </div>
        ))}
      </div>

      {/* Expand/Details */}
      <div className="flex gap-2">
        <button
          onClick={() => setExpanded(!expanded)}
          className="flex-1 py-2 text-sm text-primary hover:text-primary-container transition-colors font-body"
        >
          {expanded ? 'Show Less' : `View All ${positiveFactors.length + challengingFactors.length} Factors`}
        </button>
        {onViewDetails && (
          <button
            onClick={onViewDetails}
            className="px-4 py-2 text-sm btn-primary rounded-lg transition-colors"
          >
            Details
          </button>
        )}
      </div>

      {/* Expanded Factors */}
      {expanded && (
        <div className="mt-4 pt-4 border-t border-outline-variant/30 space-y-3">
          {positiveFactors.length > 0 && (
            <div>
              <h4 className="text-sm font-medium text-tertiary mb-2 font-label">Positive Factors</h4>
              <div className="space-y-1">
                {positiveFactors.map((factor, idx) => (
                  <div key={idx} className="flex items-center gap-2 text-sm text-on-surface font-body">
                    <span className="text-tertiary">✓</span>
                    <span>{factor}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
          {challengingFactors.length > 0 && (
            <div>
              <h4 className="text-sm font-medium text-primary mb-2 font-label">Challenges</h4>
              <div className="space-y-1">
                {challengingFactors.map((factor, idx) => (
                  <div key={idx} className="flex items-center gap-2 text-sm text-on-surface-variant font-body">
                    <span className="text-primary">⚠</span>
                    <span>{factor}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export function CategoryScoreGrid({ scores, onCategoryClick }) {
  const categories = Object.keys(CATEGORY_CONFIG);

  return (
    <div className="bg-surface-container-low rounded-xl p-4 border border-outline-variant/30">
      <h3 className="text-sm font-medium text-on-surface-variant mb-4 font-label">DEEP MATRIX INSIGHTS</h3>
      <div className="grid grid-cols-2 gap-3">
        {categories.map((cat) => {
          const score = scores[cat] || 0.5;
          const config = CATEGORY_CONFIG[cat];
          const percentage = Math.round(score * 100);

          return (
            <button
              key={cat}
              onClick={() => onCategoryClick?.(cat)}
              className="flex items-center gap-2 p-3 bg-surface-container rounded-lg hover:bg-surface-container-high transition-colors text-left"
            >
              <span className="text-xl">{config.icon}</span>
              <div className="flex-1 min-w-0">
                <div className="text-sm text-on-surface font-body">{config.label}</div>
                <div className="flex items-center gap-2">
                  <div className="flex-1 h-2 bg-surface-container-high rounded-full overflow-hidden">
                    <div
                      className={`h-full ${COLOR_CLASSES[config.color]}`}
                      style={{ width: `${percentage}%` }}
                    />
                  </div>
                  <span className="text-xs text-on-surface-variant font-label">{percentage}%</span>
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}

export default DeepMatrixScoreCard;
