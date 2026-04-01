/**
 * Feedback Screen
 * ================
 *
 * Prediction tracking and outcome feedback collection.
 * Enables continuous learning of the ML models.
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useStore } from '../store';
import { PredictionCard } from '../components/PredictionCard';
import { ConfidenceMeter } from '../components/PredictionCard';
import { submitPredictionFeedback, getFeedbackStats, listPredictions } from '../lib/api';

export default function FeedbackScreen() {
  const navigate = useNavigate();
  const { sessionId, chartDigest } = useStore();

  const [predictions, setPredictions] = useState([]);
  const [stats, setStats] = useState(null);
  const [filter, setFilter] = useState('all'); // all, active, past
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);

  useEffect(() => {
    loadPredictions();
    loadStats();
  }, [sessionId]);

  const loadPredictions = async () => {
    if (!sessionId) return;
    setInitialLoading(true);
    try {
      const data = await listPredictions(sessionId);
      // Normalize prediction data from API
      const normalizedPredictions = (data.predictions || data || []).map(p => ({
        id: p.id || p.prediction_id,
        title: p.title || p.prediction_text || 'Prediction',
        category: p.category || 'general',
        start_date: p.start_date || p.window_start,
        end_date: p.end_date || p.window_end,
        confidence: p.confidence || p.confidence_score || 0.7,
        status: p.status || (new Date(p.end_date || p.window_end) < new Date() ? 'expired' : 'active'),
        feedback: p.feedback || p.user_feedback,
        mahadasha_lord: p.mahadasha_lord || p.dasha_info?.mahadasha,
        antardasha_lord: p.antardasha_lord || p.dasha_info?.antardasha,
        key_factors: p.key_factors || p.factors || [],
      }));
      setPredictions(normalizedPredictions);
    } catch (err) {
      console.error('Failed to load predictions:', err);
      setPredictions([]);
    } finally {
      setInitialLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      const data = await getFeedbackStats();
      setStats(data);
    } catch (err) {
      console.error('Failed to load stats:', err);
    }
  };

  const handleTrack = (predictionId) => {
    setPredictions(prev => prev.map(p =>
      p.id === predictionId ? { ...p, tracked: true } : p
    ));
  };

  const handleFeedback = async (predictionId, outcome) => {
    setLoading(true);
    try {
      await submitPredictionFeedback({
        prediction_id: predictionId,
        chart_id: sessionId,
        user_id: sessionId,
        actual_outcome: outcome === 'confirmed' ? 1.0 : outcome === 'waiting' ? 0.5 : 0.0,
      });

      setPredictions(prev => prev.map(p =>
        p.id === predictionId ? { ...p, feedback: outcome, status: outcome === 'waiting' ? 'active' : 'expired' } : p
      ));

      loadStats();
    } catch (err) {
      console.error('Failed to submit feedback:', err);
    } finally {
      setLoading(false);
    }
  };

  const filteredPredictions = predictions.filter(p => {
    if (filter === 'active') return p.status === 'active' && !p.feedback;
    if (filter === 'past') return p.feedback;
    return true;
  });

  const calculateAccuracy = () => {
    const withFeedback = predictions.filter(p => p.feedback);
    if (withFeedback.length === 0) return null;
    const correct = withFeedback.filter(p => p.feedback === 'confirmed').length;
    return Math.round((correct / withFeedback.length) * 100);
  };

  const accuracy = calculateAccuracy();

  return (
    <div className="min-h-screen bg-[#f5f0e8] pb-20">
      {/* Header */}
      <div className="bg-gradient-to-b from-amber-100 to-transparent p-4 pb-6">
        <div className="flex items-center gap-3 mb-4">
          <button
            onClick={() => navigate(-1)}
            className="p-2 bg-white/70 rounded-lg border border-amber-200 text-amber-800"
          >
            ←
          </button>
          <div>
            <h1 className="text-xl font-bold text-amber-900">Your Predictions</h1>
            <p className="text-sm text-amber-700/70">Track outcomes & improve accuracy</p>
          </div>
        </div>

        {/* Stats Summary */}
        <div className="grid grid-cols-3 gap-3">
          <div className="bg-white/80 backdrop-blur rounded-xl p-3 text-center border border-amber-200">
            <div className="text-2xl font-bold text-amber-900">
              {predictions.filter(p => p.status === 'active' && !p.feedback).length}
            </div>
            <div className="text-xs text-amber-700/70">Active</div>
          </div>
          <div className="bg-white/80 backdrop-blur rounded-xl p-3 text-center border border-amber-200">
            <div className="text-2xl font-bold text-amber-900">
              {predictions.filter(p => p.feedback).length}
            </div>
            <div className="text-xs text-amber-700/70">Completed</div>
          </div>
          <div className="bg-white/80 backdrop-blur rounded-xl p-3 text-center border border-amber-200">
            <div className="text-2xl font-bold text-green-600">
              {accuracy !== null ? `${accuracy}%` : '-'}
            </div>
            <div className="text-xs text-amber-700/70">Accuracy</div>
          </div>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="px-4 mb-4">
        <div className="flex gap-2 bg-white/60 rounded-xl p-1 border border-amber-200">
          {[
            { id: 'all', label: 'All' },
            { id: 'active', label: 'Awaiting' },
            { id: 'past', label: 'Completed' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setFilter(tab.id)}
              className={`
                flex-1 py-2 rounded-lg text-sm font-medium transition-colors
                ${filter === tab.id
                  ? 'bg-amber-600 text-white'
                  : 'text-amber-700 hover:text-amber-900'
                }
              `}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Predictions List */}
      <div className="px-4 space-y-4">
        {initialLoading ? (
          <div className="text-center py-12">
            <div className="w-8 h-8 border-2 border-amber-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
            <p className="text-amber-700/70">Loading predictions...</p>
          </div>
        ) : filteredPredictions.length === 0 ? (
          <div className="text-center py-12">
            <span className="text-4xl mb-4 block">📊</span>
            <p className="text-amber-700/70">
              {predictions.length === 0
                ? 'No predictions yet. Generate a forecast to get started.'
                : 'No predictions in this category'}
            </p>
            <button
              onClick={() => navigate('/forecast')}
              className="mt-4 text-amber-600 hover:text-amber-700"
            >
              Generate Forecast →
            </button>
          </div>
        ) : (
          filteredPredictions.map((prediction) => (
            <PredictionCard
              key={prediction.id}
              prediction={prediction}
              showFeedback={prediction.status === 'active' && !prediction.feedback}
              onTrack={() => handleTrack(prediction.id)}
              onFeedback={(id, outcome) => handleFeedback(id, outcome)}
              onViewDetails={() => {}}
            />
          ))
        )}
      </div>

      {/* ML Contribution Info */}
      <div className="px-4 mt-6">
        <div className="bg-gradient-to-r from-amber-100 to-orange-100 rounded-xl p-4 border border-amber-300">
          <div className="flex items-start gap-3">
            <span className="text-2xl">🧠</span>
            <div>
              <h3 className="font-medium text-amber-900 mb-1">ML Model Improvement</h3>
              <p className="text-sm text-amber-700/80 mb-3">
                Your feedback is training the AI. Each confirmed or denied prediction
                helps improve accuracy for everyone with similar chart patterns.
              </p>
              <div className="flex items-center gap-4 text-sm">
                <div className="flex items-center gap-2">
                  <span className="text-green-600">✓</span>
                  <span className="text-amber-800">{predictions.filter(p => p.feedback === 'confirmed').length} confirmed</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-red-500">✗</span>
                  <span className="text-amber-800">{predictions.filter(p => p.feedback === 'incorrect').length} incorrect</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Model Stats */}
      {stats?.status === 'success' && stats.metrics && (
        <div className="px-4 mt-4">
          <div className="bg-white/60 rounded-xl p-4 border border-amber-200">
            <h3 className="text-sm font-medium text-amber-700 mb-3">MODEL PERFORMANCE</h3>
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <span className="text-amber-600">MAE:</span>
                <span className="text-amber-900 ml-2">{stats.metrics.mae?.toFixed(3) || 'N/A'}</span>
              </div>
              <div>
                <span className="text-amber-600">RMSE:</span>
                <span className="text-amber-900 ml-2">{stats.metrics.rmse?.toFixed(3) || 'N/A'}</span>
              </div>
              <div>
                <span className="text-amber-600">Accuracy:</span>
                <span className="text-amber-900 ml-2">
                  {stats.metrics.accuracy_at_threshold
                    ? `${(stats.metrics.accuracy_at_threshold * 100).toFixed(1)}%`
                    : 'N/A'}
                </span>
              </div>
              <div>
                <span className="text-amber-600">Rating:</span>
                <span className="text-amber-900 ml-2">
                  {stats.metrics.avg_accuracy_rating?.toFixed(1) || 'N/A'}/5
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* How It Works */}
      <div className="px-4 mt-4 mb-6">
        <details className="bg-white/60 rounded-xl border border-amber-200">
          <summary className="p-4 cursor-pointer text-sm text-amber-700 hover:text-amber-800">
            How does feedback improve predictions?
          </summary>
          <div className="px-4 pb-4 text-sm text-amber-700/70 space-y-2">
            <p>
              1. <strong className="text-amber-800">Pattern Recognition:</strong> When you confirm
              a prediction, we record the astrological configuration that led to that outcome.
            </p>
            <p>
              2. <strong className="text-amber-800">Model Training:</strong> Your feedback is added
              to our training data, improving predictions for similar chart patterns.
            </p>
            <p>
              3. <strong className="text-amber-800">Calibration:</strong> We adjust confidence
              scores based on actual accuracy rates.
            </p>
            <p>
              4. <strong className="text-amber-800">Community Benefit:</strong> Everyone with
              similar planetary configurations benefits from your verified outcomes.
            </p>
          </div>
        </details>
      </div>
    </div>
  );
}
