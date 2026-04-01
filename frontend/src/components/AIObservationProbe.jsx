/**
 * AI Observation Probe Component
 * ===============================
 *
 * Displays AI-generated observations about the user's chart
 * with confirmation buttons for feedback collection.
 */

import React, { useState } from 'react';

export function AIObservationProbe({
  observation,
  onConfirm,
  onPartial,
  onDeny,
  isLoading = false,
}) {
  const [response, setResponse] = useState(null);
  const [animating, setAnimating] = useState(false);

  const handleResponse = async (type, handler) => {
    setAnimating(true);
    setResponse(type);

    // Animate out
    await new Promise(resolve => setTimeout(resolve, 300));

    // Call handler
    handler?.();
  };

  if (response) {
    return (
      <div className={`
        bg-surface-container-low rounded-xl border border-outline-variant/30 p-4
        transition-all duration-300 ${animating ? 'opacity-50 scale-95' : ''}
      `}>
        <div className="flex items-center gap-3">
          <span className="text-2xl">
            {response === 'confirm' ? '✅' : response === 'partial' ? '🤔' : '❌'}
          </span>
          <div>
            <p className="text-sm text-on-surface font-body">
              {response === 'confirm' ? 'Thanks! This helps calibrate predictions.' :
               response === 'partial' ? 'Noted. We\'ll adjust our analysis.' :
               'Understood. Birth time might need rectification.'}
            </p>
            <p className="text-xs text-on-surface-variant mt-1 font-label">
              Trust score {response === 'confirm' ? 'increased' : response === 'deny' ? 'adjusted' : 'noted'}
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-r from-primary/10 to-secondary/10 rounded-xl border border-primary/30 overflow-hidden">
      {/* Header */}
      <div className="px-4 py-2 bg-primary/10 border-b border-primary/20 flex items-center gap-2">
        <span className="text-primary">🔍</span>
        <span className="text-sm font-medium text-primary font-label">AI OBSERVATION</span>
        <span className="text-xs text-on-surface-variant font-label">(Click to confirm)</span>
      </div>

      {/* Observation */}
      <div className="p-4">
        <p className="text-on-surface leading-relaxed font-body">
          {observation.text}
        </p>

        {/* Context */}
        {observation.context && (
          <div className="mt-3 flex items-center gap-2 text-xs text-on-surface-variant font-label">
            <span>Based on:</span>
            <span className="px-2 py-0.5 bg-surface-container rounded">{observation.context}</span>
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="p-4 pt-0 flex gap-2">
        <button
          onClick={() => handleResponse('confirm', onConfirm)}
          disabled={isLoading}
          className="flex-1 py-3 bg-tertiary/20 hover:bg-tertiary/30 text-tertiary disabled:opacity-50 rounded-lg font-medium transition-colors flex items-center justify-center gap-2 font-body"
        >
          <span>✓</span>
          <span>Yes, exactly</span>
        </button>
        <button
          onClick={() => handleResponse('partial', onPartial)}
          disabled={isLoading}
          className="flex-1 py-3 bg-secondary/20 hover:bg-secondary/30 text-secondary disabled:opacity-50 rounded-lg font-medium transition-colors flex items-center justify-center gap-2 font-body"
        >
          <span>~</span>
          <span>Partially</span>
        </button>
        <button
          onClick={() => handleResponse('deny', onDeny)}
          disabled={isLoading}
          className="flex-1 py-3 bg-surface-container hover:bg-surface-container-high text-on-surface-variant disabled:opacity-50 rounded-lg font-medium transition-colors flex items-center justify-center gap-2 font-body"
        >
          <span>✗</span>
          <span>Not really</span>
        </button>
      </div>
    </div>
  );
}

export function AIObservationStack({
  observations = [],
  onRespond,
  maxVisible = 1,
}) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [responses, setResponses] = useState({});

  const visibleObservations = observations.slice(currentIndex, currentIndex + maxVisible);
  const hasMore = currentIndex + maxVisible < observations.length;
  const remaining = observations.length - currentIndex - maxVisible;

  const handleRespond = (observationId, response) => {
    setResponses(prev => ({ ...prev, [observationId]: response }));
    onRespond?.(observationId, response);

    // Auto-advance after response
    setTimeout(() => {
      if (currentIndex < observations.length - 1) {
        setCurrentIndex(prev => prev + 1);
      }
    }, 1000);
  };

  if (observations.length === 0) {
    return null;
  }

  return (
    <div className="space-y-3">
      {visibleObservations.map((obs, idx) => (
        <AIObservationProbe
          key={obs.id || idx}
          observation={obs}
          onConfirm={() => handleRespond(obs.id, 'confirm')}
          onPartial={() => handleRespond(obs.id, 'partial')}
          onDeny={() => handleRespond(obs.id, 'deny')}
        />
      ))}

      {hasMore && (
        <div className="text-center">
          <span className="text-xs text-on-surface-variant font-label">
            {remaining} more observation{remaining > 1 ? 's' : ''} to review
          </span>
        </div>
      )}
    </div>
  );
}

export function QuickEventProbe({
  question,
  year,
  category,
  onYes,
  onNo,
  onAddDetails,
}) {
  const [answered, setAnswered] = useState(false);
  const [answer, setAnswer] = useState(null);

  const CATEGORY_ICONS = {
    career: '💼',
    relationship: '💕',
    health: '🏥',
    finance: '💰',
    education: '📚',
    spiritual: '🧘',
  };

  const handleAnswer = (isYes) => {
    setAnswered(true);
    setAnswer(isYes);
    if (isYes) {
      onYes?.();
    } else {
      onNo?.();
    }
  };

  if (answered) {
    return (
      <div className="bg-surface-container-low rounded-lg p-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-lg">{answer ? '✅' : '❌'}</span>
          <span className="text-sm text-on-surface-variant font-body">{question}</span>
        </div>
        {answer && onAddDetails && (
          <button
            onClick={onAddDetails}
            className="text-xs text-primary hover:text-primary-container font-label"
          >
            Add details
          </button>
        )}
      </div>
    );
  }

  return (
    <div className="bg-surface-container-low rounded-lg p-4 border border-outline-variant/30">
      <div className="flex items-start gap-3">
        <span className="text-2xl">{CATEGORY_ICONS[category] || '📅'}</span>
        <div className="flex-1">
          <p className="text-on-surface font-body">{question}</p>
          {year && (
            <p className="text-xs text-on-surface-variant mt-1 font-label">Around {year}</p>
          )}
        </div>
      </div>
      <div className="flex gap-2 mt-3">
        <button
          onClick={() => handleAnswer(true)}
          className="flex-1 py-2 bg-tertiary/20 hover:bg-tertiary/30 text-tertiary rounded-lg text-sm font-medium transition-colors font-body"
        >
          Yes
        </button>
        <button
          onClick={() => handleAnswer(false)}
          className="flex-1 py-2 bg-surface-container hover:bg-surface-container-high text-on-surface-variant rounded-lg text-sm font-medium transition-colors font-body"
        >
          No
        </button>
      </div>
    </div>
  );
}

export default AIObservationProbe;
