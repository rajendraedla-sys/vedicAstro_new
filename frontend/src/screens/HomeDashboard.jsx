/**
 * Home Dashboard Screen - Vedic Modernism Design
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useStore } from '../store';
import { CategoryScoreGrid } from '../components/DeepMatrixScoreCard';
import { DashaPeriodCard } from '../components/DashaPeriodCard';
import { PredictionMiniCard } from '../components/PredictionCard';
import { api, generateForecast, listPredictions } from '../lib/api';
import { Sparkles, ArrowRight, Calendar, TrendingUp, Zap } from 'lucide-react';

const QUICK_ACTIONS = [
  { id: 'chart', icon: '📊', label: 'Chart', route: '/chart', requiresChart: true },
  { id: 'forecast', icon: '🔮', label: 'Forecast', route: '/forecast', requiresChart: true },
  { id: 'names', icon: '🔤', label: 'Names', route: '/name-analysis', requiresChart: false },
  { id: 'oracle', icon: '💬', label: 'Oracle', route: '/oracle', requiresTrust: 65 },
];

const DASHA_INTERPRETATIONS = {
  Sun: {
    theme: 'A period of leadership, authority, and self-expression. Focus on career and public recognition.',
    bestFor: ['Leadership', 'Government', 'Politics', 'Father matters'],
    caution: ['Ego conflicts', 'Health (heart)', 'Authority issues'],
  },
  Moon: {
    theme: 'A period of emotional growth, nurturing, and intuition. Focus on home and relationships.',
    bestFor: ['Home', 'Mother', 'Travel', 'Public dealing'],
    caution: ['Emotional decisions', 'Mental stress', 'Fluctuations'],
  },
  Mars: {
    theme: 'A period of energy, action, and courage. Focus on property and siblings.',
    bestFor: ['Property', 'Sports', 'Surgery', 'Technical work'],
    caution: ['Accidents', 'Anger', 'Conflicts', 'Impulsive decisions'],
  },
  Mercury: {
    theme: 'A period of communication, learning, and commerce. Focus on skills and networking.',
    bestFor: ['Education', 'Business', 'Writing', 'Communication'],
    caution: ['Nervous tension', 'Overthinking', 'Skin issues'],
  },
  Jupiter: {
    theme: 'A period of wisdom, expansion, and good fortune. Focus on growth and spirituality.',
    bestFor: ['Higher education', 'Children', 'Spirituality', 'Finance'],
    caution: ['Overconfidence', 'Weight gain', 'Excess'],
  },
  Venus: {
    theme: 'A period of love, luxury, and creativity. Focus on relationships and comforts.',
    bestFor: ['Marriage', 'Arts', 'Vehicles', 'Luxury'],
    caution: ['Overindulgence', 'Relationship drama', 'Expenses'],
  },
  Saturn: {
    theme: 'A period of discipline, hard work, and karmic lessons. Focus on duty and persistence.',
    bestFor: ['Career building', 'Real estate', 'Discipline', 'Long-term goals'],
    caution: ['Delays', 'Health (chronic)', 'Depression', 'Loneliness'],
  },
  Rahu: {
    theme: 'A period of ambition, transformation, and unconventional paths. Focus on material gains.',
    bestFor: ['Foreign connections', 'Technology', 'Research', 'Sudden gains'],
    caution: ['Deception', 'Obsession', 'Unconventional risks'],
  },
  Ketu: {
    theme: 'A period of spirituality, detachment, and inner wisdom. Focus on liberation and healing.',
    bestFor: ['Spirituality', 'Occult', 'Research', 'Letting go'],
    caution: ['Confusion', 'Health (unexplained)', 'Losses', 'Isolation'],
  },
};

const getDashaInterpretation = (mahadasha, antardasha) => {
  const mdInterp = DASHA_INTERPRETATIONS[mahadasha] || DASHA_INTERPRETATIONS.Saturn;
  const adInterp = DASHA_INTERPRETATIONS[antardasha] || {};

  let theme = mdInterp.theme;
  if (antardasha && DASHA_INTERPRETATIONS[antardasha]) {
    const adTheme = DASHA_INTERPRETATIONS[antardasha].theme.split('.')[0];
    theme = `${mdInterp.theme.split('.')[0]} with ${antardasha} sub-period bringing ${adTheme.toLowerCase()}.`;
  }

  const bestFor = [...new Set([...(mdInterp.bestFor || []).slice(0, 2), ...(adInterp.bestFor || []).slice(0, 1)])];
  const caution = [...new Set([...(mdInterp.caution || []).slice(0, 1), ...(adInterp.caution || []).slice(0, 1)])];

  return { theme, bestFor, caution };
};

export default function HomeDashboard() {
  const navigate = useNavigate();
  const { sessionId, hasChart, chartDigest, trustScore, birthData, eventsCount } = useStore();

  const [deepMatrixStatus, setDeepMatrixStatus] = useState(null);
  const [categoryScores, setCategoryScores] = useState({});
  const [recentPredictions, setRecentPredictions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, [sessionId, hasChart]);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      const statusRes = await api.get('/api/deep-matrix/status');
      setDeepMatrixStatus(statusRes.data);

      if (hasChart && chartDigest && sessionId) {
        try {
          const forecastData = await generateForecast(sessionId, 1);
          if (forecastData?.category_outlook) {
            const scores = {};
            Object.entries(forecastData.category_outlook).forEach(([category, data]) => {
              scores[category] = data.score || data.outlook_score || 0.5;
            });
            setCategoryScores(scores);
          } else if (forecastData?.windows?.[0]?.category_scores) {
            setCategoryScores(forecastData.windows[0].category_scores);
          }
        } catch (err) {
          if (chartDigest.category_scores) {
            setCategoryScores(chartDigest.category_scores);
          }
        }

        try {
          const predData = await listPredictions(sessionId);
          const predictions = predData.predictions || predData || [];
          setRecentPredictions(predictions.slice(0, 3));
        } catch (err) {
          console.error('Failed to load predictions:', err);
        }
      }
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getTrustStage = () => {
    if (trustScore >= 85) return { label: 'Oracle Ready', color: 'text-tertiary' };
    if (trustScore >= 65) return { label: 'Calibrated', color: 'text-tertiary' };
    if (trustScore >= 40) return { label: 'Trusting', color: 'text-secondary' };
    if (trustScore >= 20) return { label: 'Building', color: 'text-secondary' };
    return { label: 'Observing', color: 'text-on-surface-variant' };
  };

  const trustStage = getTrustStage();

  const handleQuickAction = (action) => {
    if (action.requiresChart && !hasChart) {
      navigate('/birth');
      return;
    }
    if (action.requiresTrust && trustScore < action.requiresTrust) return;
    navigate(action.route);
  };

  const handleCategoryClick = (category) => {
    navigate('/forecast', { state: { category } });
  };

  // No chart state - show onboarding
  if (!hasChart) {
    return (
      <div className="min-h-screen bg-surface pt-16 p-4 flex flex-col">
        {/* Header */}
        <div className="text-center py-8">
          <h1 className="text-4xl font-headline text-on-surface mb-2">
            Welcome to <span className="text-primary italic">JyotishAI</span>
          </h1>
          <p className="text-on-surface-variant font-body">
            AI-powered Vedic Astrology Predictions
          </p>
        </div>

        {/* Onboarding Card */}
        <div className="flex-1 flex items-center justify-center">
          <div className="bg-surface-container-low rounded-2xl p-8 max-w-md w-full text-center shadow-card">
            <div className="w-20 h-20 bg-secondary-container rounded-full mx-auto flex items-center justify-center mb-6">
              <Sparkles className="w-10 h-10 text-on-secondary-container" />
            </div>

            <h2 className="text-2xl font-headline text-on-surface mb-3">
              Begin Your Journey
            </h2>

            <p className="text-on-surface-variant mb-6 font-body">
              Share your birth details to unlock personalized AI predictions
              powered by 2,500+ astrological features.
            </p>

            <div className="space-y-3 text-left mb-8">
              {[
                'Accurate chart calculation',
                'ML-powered predictions',
                '10-year life forecast',
                'Continuous learning from your feedback'
              ].map((item, i) => (
                <div key={i} className="flex items-center gap-3 text-on-surface">
                  <span className="text-tertiary">✓</span>
                  <span className="font-body">{item}</span>
                </div>
              ))}
            </div>

            <button
              onClick={() => navigate('/birth')}
              className="w-full py-4 btn-primary text-lg flex items-center justify-center gap-2"
            >
              Enter Birth Details
              <ArrowRight size={20} />
            </button>

            <p className="text-xs text-on-surface-variant mt-4 font-label">
              Your data is encrypted and never shared
            </p>
          </div>
        </div>

        {/* Deep Matrix Status */}
        {deepMatrixStatus && (
          <div className="mt-auto pt-4 border-t border-outline-variant/20">
            <div className="flex items-center justify-center gap-2 text-xs text-on-surface-variant font-label">
              <span className="w-2 h-2 bg-tertiary rounded-full animate-pulse" />
              <span>Deep Matrix v{deepMatrixStatus.version} • {deepMatrixStatus.feature_count} features</span>
            </div>
          </div>
        )}
      </div>
    );
  }

  // Has chart - show full dashboard
  return (
    <div className="min-h-screen bg-surface pt-16 pb-24">
      {/* Hero Header */}
      <div className="bg-gradient-to-b from-surface-container-low to-surface p-6 pb-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-headline text-on-surface">
              {birthData?.name || 'Your Chart'}
            </h1>
            <p className="text-sm text-on-surface-variant font-label">
              {birthData?.dob || 'Birth data loaded'}
            </p>
          </div>
          <button
            onClick={() => navigate('/chart')}
            className="p-3 bg-surface-container-high rounded-xl hover:bg-surface-container-highest transition-colors"
          >
            <span className="text-2xl">📊</span>
          </button>
        </div>

        {/* Trust Score Card */}
        <div className="bg-surface-container-lowest rounded-xl p-5 shadow-card">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-secondary-container rounded-full flex items-center justify-center">
                <Zap size={16} className="text-on-secondary-container" />
              </div>
              <span className="text-sm text-on-surface-variant font-label uppercase tracking-wider">Trust Level</span>
            </div>
            <span className={`text-sm font-semibold ${trustStage.color}`}>
              {trustStage.label}
            </span>
          </div>

          <div className="relative h-2 bg-surface-container-highest rounded-full overflow-hidden mb-3">
            <div
              className="absolute inset-y-0 left-0 bg-secondary-container transition-all duration-500 rounded-full"
              style={{ width: `${trustScore}%` }}
            />
            <div className="absolute inset-y-0 left-[65%] w-0.5 bg-outline-variant/30" />
          </div>

          <div className="flex items-center justify-between text-xs font-label">
            <span className="text-on-surface-variant">{Math.round(trustScore)}%</span>
            {trustScore < 65 && (
              <span className="text-on-surface-variant">
                {Math.ceil(65 - trustScore)}% to unlock Oracle
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="px-4 mb-6">
        <div className="grid grid-cols-4 gap-3">
          {QUICK_ACTIONS.map((action) => {
            const disabled = (action.requiresChart && !hasChart) ||
                           (action.requiresTrust && trustScore < action.requiresTrust);

            return (
              <button
                key={action.id}
                onClick={() => handleQuickAction(action)}
                disabled={disabled}
                className={`
                  flex flex-col items-center gap-2 p-4 rounded-xl transition-all card-hover
                  ${disabled
                    ? 'bg-surface-container-low/50 opacity-40'
                    : 'bg-surface-container-low hover:bg-surface-container'
                  }
                `}
              >
                <span className="text-2xl">{action.icon}</span>
                <span className="text-xs text-on-surface font-label font-medium">{action.label}</span>
                {action.requiresTrust && trustScore < action.requiresTrust && (
                  <span className="text-[10px] text-on-surface-variant font-label">
                    {action.requiresTrust}%
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </div>

      {/* Current Dasha */}
      <div className="px-4 mb-6">
        {(() => {
          const mahadasha = chartDigest?.current_dasha?.mahadasha || chartDigest?.active_dasha?.maha_dasha || 'Saturn';
          const antardasha = chartDigest?.current_dasha?.antardasha || chartDigest?.active_dasha?.antar_dasha || 'Mercury';
          const interpretation = getDashaInterpretation(mahadasha, antardasha);
          return (
            <DashaPeriodCard
              mahadasha={mahadasha}
              antardasha={antardasha}
              pratyantardasha={chartDigest?.current_dasha?.pratyantardasha}
              startDate={chartDigest?.active_dasha?.start || chartDigest?.current_dasha?.start_date}
              endDate={chartDigest?.active_dasha?.end || chartDigest?.current_dasha?.end_date}
              theme={interpretation.theme}
              bestFor={interpretation.bestFor}
              caution={interpretation.caution}
              onViewPast={() => navigate('/nadi')}
              onViewFuture={() => navigate('/forecast')}
            />
          );
        })()}
      </div>

      {/* Category Scores */}
      <div className="px-4 mb-6">
        <CategoryScoreGrid
          scores={categoryScores}
          onCategoryClick={handleCategoryClick}
        />
      </div>

      {/* Stats Row */}
      <div className="px-4 mb-6">
        <div className="grid grid-cols-3 gap-3">
          <div className="bg-surface-container-low rounded-xl p-4 text-center">
            <div className="flex items-center justify-center mb-2">
              <Calendar size={16} className="text-secondary" />
            </div>
            <div className="text-2xl font-headline text-on-surface">{eventsCount}</div>
            <div className="text-xs text-on-surface-variant font-label">Events</div>
          </div>
          <div className="bg-surface-container-low rounded-xl p-4 text-center">
            <div className="flex items-center justify-center mb-2">
              <TrendingUp size={16} className="text-secondary" />
            </div>
            <div className="text-2xl font-headline text-on-surface">
              {recentPredictions.length || 0}
            </div>
            <div className="text-xs text-on-surface-variant font-label">Predictions</div>
          </div>
          <div className="bg-surface-container-low rounded-xl p-4 text-center">
            <div className="flex items-center justify-center mb-2">
              <Sparkles size={16} className="text-primary" />
            </div>
            <div className="text-2xl font-headline text-primary">
              {deepMatrixStatus?.feature_count || 2584}
            </div>
            <div className="text-xs text-on-surface-variant font-label">Features</div>
          </div>
        </div>
      </div>

      {/* Recent Predictions */}
      {recentPredictions.length > 0 && (
        <div className="px-4 mb-6">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-label font-semibold text-on-surface-variant uppercase tracking-wider">
              Recent Predictions
            </h2>
            <button
              onClick={() => navigate('/feedback')}
              className="text-xs text-primary font-label font-semibold"
            >
              View All
            </button>
          </div>
          <div className="space-y-2">
            {recentPredictions.map((pred, idx) => (
              <PredictionMiniCard
                key={idx}
                prediction={pred}
                onClick={() => navigate('/feedback', { state: { prediction: pred } })}
              />
            ))}
          </div>
        </div>
      )}

      {/* Generate Forecast CTA */}
      <div className="px-4 mb-6">
        <button
          onClick={() => navigate('/forecast')}
          className="w-full py-4 btn-primary text-lg flex items-center justify-center gap-3"
        >
          <Sparkles size={20} />
          <span>Generate 10-Year Forecast</span>
        </button>
      </div>

      {/* Deep Matrix Info */}
      <div className="px-4">
        <div className="bg-surface-container-low rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2">
            <span className="w-2 h-2 bg-tertiary rounded-full animate-pulse" />
            <span className="text-sm font-label font-medium text-on-surface">Deep Matrix Active</span>
          </div>
          <p className="text-xs text-on-surface-variant font-body">
            Analyzing your chart with {deepMatrixStatus?.feature_count || 2584} features.
            {eventsCount > 0 && ` ${eventsCount} verified events improving accuracy.`}
          </p>
        </div>
      </div>
    </div>
  );
}
