/**
 * Prediction Card Component
 * =========================
 *
 * Displays a prediction window with confidence meter,
 * tracking status, and feedback buttons.
 */

import React, { useState } from 'react';

const STATUS_CONFIG = {
  active: { label: 'Active', color: 'bg-green-500', textColor: 'text-green-400' },
  upcoming: { label: 'Upcoming', color: 'bg-blue-500', textColor: 'text-blue-400' },
  expired: { label: 'Expired', color: 'bg-gray-500', textColor: 'text-gray-400' },
  confirmed: { label: 'Confirmed', color: 'bg-emerald-500', textColor: 'text-emerald-400' },
  incorrect: { label: 'Incorrect', color: 'bg-red-500', textColor: 'text-red-400' },
};

const CATEGORY_ICONS = {
  career: '💼',
  relationship: '💕',
  health: '🏥',
  finance: '💰',
  education: '📚',
  spiritual: '🧘',
  travel: '✈️',
  general: '🔮',
};

export function ConfidenceMeter({ confidence, size = 'md' }) {
  const percentage = Math.round(confidence * 100);
  const sizeClasses = {
    sm: 'h-2',
    md: 'h-3',
    lg: 'h-4',
  };

  const getColor = (conf) => {
    if (conf >= 0.8) return 'bg-green-500';
    if (conf >= 0.6) return 'bg-yellow-500';
    if (conf >= 0.4) return 'bg-orange-500';
    return 'bg-red-500';
  };

  return (
    <div className="flex items-center gap-2">
      <div className={`flex-1 ${sizeClasses[size]} bg-gray-700 rounded-full overflow-hidden`}>
        <div
          className={`h-full ${getColor(confidence)} transition-all duration-500`}
          style={{ width: `${percentage}%` }}
        />
      </div>
      <span className="text-sm font-medium text-gray-300">{percentage}%</span>
    </div>
  );
}

export function PredictionCard({
  prediction,
  onTrack,
  onFeedback,
  onViewDetails,
  showFeedback = false,
}) {
  const [isTracking, setIsTracking] = useState(prediction.tracked || false);
  const [feedbackGiven, setFeedbackGiven] = useState(prediction.feedback || null);

  const status = prediction.status || 'upcoming';
  const statusConfig = STATUS_CONFIG[status];
  const icon = CATEGORY_ICONS[prediction.category] || '🔮';

  const handleTrack = () => {
    setIsTracking(true);
    onTrack?.(prediction.id);
  };

  const handleFeedback = (outcome) => {
    setFeedbackGiven(outcome);
    onFeedback?.(prediction.id, outcome);
  };

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'short', year: 'numeric' });
  };

  const getDaysRemaining = () => {
    if (!prediction.end_date) return null;
    const end = new Date(prediction.end_date);
    const now = new Date();
    const days = Math.ceil((end - now) / (1000 * 60 * 60 * 24));
    if (days < 0) return 'Expired';
    if (days === 0) return 'Ends today';
    return `${days} days left`;
  };

  return (
    <div className="bg-gray-800/50 backdrop-blur rounded-xl border border-gray-700 overflow-hidden">
      {/* Header */}
      <div className="p-4 border-b border-gray-700">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-3">
            <span className="text-2xl">{icon}</span>
            <div>
              <h3 className="font-semibold text-white">{prediction.title}</h3>
              <div className="flex items-center gap-2 mt-1">
                <span className={`text-xs px-2 py-0.5 rounded-full ${statusConfig.color} text-white`}>
                  {statusConfig.label}
                </span>
                {getDaysRemaining() && status === 'active' && (
                  <span className="text-xs text-gray-400">{getDaysRemaining()}</span>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Body */}
      <div className="p-4 space-y-4">
        {/* Time Window */}
        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-400">Prediction Window</span>
          <span className="text-gray-200">
            {formatDate(prediction.start_date)} - {formatDate(prediction.end_date)}
          </span>
        </div>

        {/* Confidence */}
        <div>
          <div className="flex items-center justify-between text-sm mb-2">
            <span className="text-gray-400">ML Confidence</span>
          </div>
          <ConfidenceMeter confidence={prediction.confidence} />
        </div>

        {/* Key Factors */}
        {prediction.key_factors && prediction.key_factors.length > 0 && (
          <div>
            <span className="text-xs text-gray-500">Key Factors:</span>
            <div className="mt-1 flex flex-wrap gap-1">
              {prediction.key_factors.slice(0, 3).map((factor, idx) => (
                <span
                  key={idx}
                  className="text-xs px-2 py-1 bg-gray-700 rounded text-gray-300"
                >
                  {factor}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Dasha Info */}
        {prediction.mahadasha_lord && (
          <div className="flex items-center gap-2 text-sm text-gray-400">
            <span>Dasha:</span>
            <span className="text-indigo-400">
              {prediction.mahadasha_lord}/{prediction.antardasha_lord}
            </span>
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="p-4 border-t border-gray-700 bg-gray-800/30">
        {showFeedback && status === 'active' && !feedbackGiven ? (
          <div className="space-y-2">
            <p className="text-sm text-gray-400 text-center">Did this happen?</p>
            <div className="flex gap-2">
              <button
                onClick={() => handleFeedback('confirmed')}
                className="flex-1 py-2 px-3 bg-green-600 hover:bg-green-500 rounded-lg text-sm font-medium transition-colors"
              >
                Yes!
              </button>
              <button
                onClick={() => handleFeedback('waiting')}
                className="flex-1 py-2 px-3 bg-gray-600 hover:bg-gray-500 rounded-lg text-sm font-medium transition-colors"
              >
                Still Waiting
              </button>
              <button
                onClick={() => handleFeedback('incorrect')}
                className="flex-1 py-2 px-3 bg-red-600 hover:bg-red-500 rounded-lg text-sm font-medium transition-colors"
              >
                No
              </button>
            </div>
          </div>
        ) : feedbackGiven ? (
          <div className="text-center">
            <span className={`text-sm ${STATUS_CONFIG[feedbackGiven]?.textColor || 'text-gray-400'}`}>
              Feedback recorded: {STATUS_CONFIG[feedbackGiven]?.label || feedbackGiven}
            </span>
          </div>
        ) : (
          <div className="flex gap-2">
            {!isTracking && status !== 'expired' && (
              <button
                onClick={handleTrack}
                className="flex-1 py-2 px-4 bg-indigo-600 hover:bg-indigo-500 rounded-lg text-sm font-medium transition-colors"
              >
                Track This Prediction
              </button>
            )}
            {isTracking && (
              <span className="flex-1 py-2 px-4 bg-indigo-900/50 rounded-lg text-sm text-center text-indigo-300">
                Tracking
              </span>
            )}
            <button
              onClick={() => onViewDetails?.(prediction)}
              className="py-2 px-4 border border-gray-600 hover:border-gray-500 rounded-lg text-sm transition-colors"
            >
              Details
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export function PredictionMiniCard({ prediction, onClick }) {
  const icon = CATEGORY_ICONS[prediction.category] || '🔮';
  const percentage = Math.round((prediction.confidence || 0.5) * 100);

  return (
    <button
      onClick={() => onClick?.(prediction)}
      className="w-full flex items-center gap-3 p-3 bg-gray-800/50 hover:bg-gray-700/50 rounded-lg border border-gray-700 transition-colors text-left"
    >
      <span className="text-xl">{icon}</span>
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-white truncate">{prediction.title}</p>
        <p className="text-xs text-gray-400">
          {new Date(prediction.start_date).toLocaleDateString('en-US', { month: 'short', year: 'numeric' })}
        </p>
      </div>
      <div className="text-right">
        <span className="text-sm font-medium text-indigo-400">{percentage}%</span>
        <p className="text-xs text-gray-500">confidence</p>
      </div>
    </button>
  );
}

export default PredictionCard;
