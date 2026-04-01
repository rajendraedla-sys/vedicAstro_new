/**
 * Forecast Screen - Vedic Modernism Design
 */

import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useStore } from '../store';
import { ForecastTimeline, WindowDetail } from '../components/ForecastTimeline';
import { generateForecast } from '../lib/api';
import { ArrowLeft, Sparkles } from 'lucide-react';

const CATEGORY_INFO = {
  career: { icon: '💼', title: 'Career & Profession', description: 'Professional growth, job changes, business success' },
  relationship: { icon: '💕', title: 'Relationships & Marriage', description: 'Love, marriage, partnerships, family bonds' },
  health: { icon: '🏥', title: 'Health & Vitality', description: 'Physical wellbeing, energy, recovery periods' },
  finance: { icon: '💰', title: 'Wealth & Finance', description: 'Income, investments, financial stability' },
  education: { icon: '📚', title: 'Education & Learning', description: 'Studies, skills, knowledge acquisition' },
  spiritual: { icon: '🧘', title: 'Spiritual Growth', description: 'Inner development, meditation, wisdom' },
};

export default function ForecastScreen() {
  const navigate = useNavigate();
  const location = useLocation();
  const { sessionId, hasChart, chartDigest } = useStore();

  const [forecast, setForecast] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState(location.state?.category || 'all');
  const [selectedWindow, setSelectedWindow] = useState(null);
  const [trackedWindows, setTrackedWindows] = useState([]);

  useEffect(() => {
    if (hasChart) {
      loadForecast();
    }
  }, [sessionId, hasChart]);

  const loadForecast = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await generateForecast(sessionId, 10);
      setForecast(data);
    } catch (err) {
      setError('Failed to generate forecast. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleTrackWindow = (window) => {
    setTrackedWindows(prev => [...prev, window]);
  };

  const handleWindowSelect = (window) => {
    setSelectedWindow(window);
  };

  const getBestPeriod = () => {
    if (!forecast?.windows) return null;
    return forecast.windows.reduce((best, w) => (w.overall_score > (best?.overall_score || 0)) ? w : best, null);
  };

  const getChallengingPeriod = () => {
    if (!forecast?.windows) return null;
    return forecast.windows.reduce((worst, w) => (w.overall_score < (worst?.overall_score || 1)) ? w : worst, null);
  };

  if (!hasChart) {
    return (
      <div className="min-h-screen bg-surface flex items-center justify-center p-4 pt-16">
        <div className="text-center">
          <Sparkles className="w-16 h-16 text-primary mx-auto mb-4" />
          <h2 className="text-xl font-headline text-on-surface mb-2">Chart Required</h2>
          <p className="text-on-surface-variant mb-6 font-body">Enter your birth details to generate a forecast</p>
          <button onClick={() => navigate('/birth')} className="px-6 py-3 btn-primary">
            Enter Birth Details
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-surface pb-24 pt-16">
      {/* Header */}
      <div className="bg-gradient-to-b from-primary-container/30 to-surface p-4 pb-6">
        <div className="flex items-center gap-3 mb-4">
          <button onClick={() => navigate(-1)} className="p-2 bg-surface-container rounded-lg hover:bg-surface-container-high transition-colors">
            <ArrowLeft size={20} className="text-on-surface" />
          </button>
          <div>
            <h1 className="text-xl font-headline text-on-surface">Life Forecast</h1>
            <p className="text-sm text-on-surface-variant font-label">10-year ML-powered prediction</p>
          </div>
        </div>

        {forecast && (
          <div className="bg-surface-container-low rounded-xl p-4 shadow-card">
            <div className="flex items-start gap-3">
              <Sparkles className="w-8 h-8 text-secondary" />
              <div className="flex-1">
                <h2 className="font-label font-medium text-on-surface mb-1">Overall Theme</h2>
                <p className="text-sm text-on-surface-variant font-body">{forecast.overall_outlook}</p>
              </div>
            </div>
          </div>
        )}
      </div>

      {loading ? (
        <div className="flex flex-col items-center justify-center py-20">
          <div className="w-16 h-16 border-4 border-primary border-t-transparent rounded-full animate-spin mb-4" />
          <p className="text-on-surface-variant font-body">Analyzing 2584 features...</p>
          <p className="text-xs text-on-surface-variant/70 mt-2 font-label">Generating your 10-year forecast</p>
        </div>
      ) : error ? (
        <div className="p-4">
          <div className="bg-error-container rounded-xl p-4 text-center">
            <p className="text-on-error-container mb-4 font-body">{error}</p>
            <button onClick={loadForecast} className="px-4 py-2 bg-error text-on-error rounded-lg transition-colors font-label">
              Retry
            </button>
          </div>
        </div>
      ) : forecast ? (
        <>
          {/* Key Periods */}
          <div className="px-4 mb-6">
            <h3 className="text-sm font-label font-medium text-on-surface-variant mb-3 uppercase tracking-wider">Key Periods</h3>
            <div className="grid grid-cols-2 gap-3">
              {getBestPeriod() && (
                <button
                  onClick={() => setSelectedWindow(getBestPeriod())}
                  className="bg-tertiary-container/30 border border-tertiary/30 rounded-xl p-3 text-left hover:bg-tertiary-container/50 transition-colors"
                >
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-lg">🌟</span>
                    <span className="text-xs text-tertiary font-label font-medium">BEST PERIOD</span>
                  </div>
                  <p className="text-sm text-on-surface font-body">
                    {new Date(getBestPeriod().start_date).toLocaleDateString('en-US', { month: 'short', year: '2-digit' })}
                    {' - '}
                    {new Date(getBestPeriod().end_date).toLocaleDateString('en-US', { month: 'short', year: '2-digit' })}
                  </p>
                  <p className="text-xs text-on-surface-variant mt-1 font-label">
                    Score: {Math.round(getBestPeriod().overall_score * 100)}%
                  </p>
                </button>
              )}

              {getChallengingPeriod() && (
                <button
                  onClick={() => setSelectedWindow(getChallengingPeriod())}
                  className="bg-secondary-container/30 border border-secondary/30 rounded-xl p-3 text-left hover:bg-secondary-container/50 transition-colors"
                >
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-lg">⚠️</span>
                    <span className="text-xs text-secondary font-label font-medium">CAUTION PERIOD</span>
                  </div>
                  <p className="text-sm text-on-surface font-body">
                    {new Date(getChallengingPeriod().start_date).toLocaleDateString('en-US', { month: 'short', year: '2-digit' })}
                    {' - '}
                    {new Date(getChallengingPeriod().end_date).toLocaleDateString('en-US', { month: 'short', year: '2-digit' })}
                  </p>
                  <p className="text-xs text-on-surface-variant mt-1 font-label">
                    Score: {Math.round(getChallengingPeriod().overall_score * 100)}%
                  </p>
                </button>
              )}
            </div>
          </div>

          {/* Timeline */}
          <div className="px-4 mb-6">
            <h3 className="text-sm font-label font-medium text-on-surface-variant mb-3 uppercase tracking-wider">Forecast Timeline</h3>
            <ForecastTimeline
              windows={forecast.windows}
              categories={Object.keys(CATEGORY_INFO)}
              onWindowSelect={handleWindowSelect}
              onTrackWindow={handleTrackWindow}
            />
          </div>

          {/* Category Forecasts */}
          {forecast.category_forecasts && (
            <div className="px-4 mb-6">
              <h3 className="text-sm font-label font-medium text-on-surface-variant mb-3 uppercase tracking-wider">Category Outlook</h3>
              <div className="space-y-3">
                {Object.entries(forecast.category_forecasts).map(([cat, data]) => {
                  const info = CATEGORY_INFO[cat];
                  if (!info) return null;

                  return (
                    <button
                      key={cat}
                      onClick={() => setSelectedCategory(cat)}
                      className="w-full bg-surface-container-low rounded-xl p-4 text-left hover:bg-surface-container transition-colors card-hover"
                    >
                      <div className="flex items-start gap-3">
                        <span className="text-2xl">{info.icon}</span>
                        <div className="flex-1">
                          <div className="flex items-center justify-between mb-1">
                            <h4 className="font-label font-medium text-on-surface">{info.title}</h4>
                            <span className="text-sm text-primary font-label">
                              {Math.round((data.average_score || 0.5) * 100)}%
                            </span>
                          </div>
                          <p className="text-xs text-on-surface-variant mb-2 font-body">{info.description}</p>
                          <div className="h-2 bg-surface-container-high rounded-full overflow-hidden">
                            <div
                              className="h-full bg-secondary-container"
                              style={{ width: `${(data.average_score || 0.5) * 100}%` }}
                            />
                          </div>
                        </div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Tracked Predictions */}
          {trackedWindows.length > 0 && (
            <div className="px-4 mb-6">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-label font-medium text-on-surface-variant uppercase tracking-wider">Tracking</h3>
                <span className="text-xs text-primary font-label">{trackedWindows.length} tracked</span>
              </div>
              <div className="bg-surface-container-low rounded-xl p-3 shadow-card">
                <p className="text-sm text-on-surface-variant font-body">
                  You're tracking {trackedWindows.length} prediction window(s). We'll remind you when outcomes are due.
                </p>
                <button
                  onClick={() => navigate('/feedback')}
                  className="mt-2 text-sm text-primary hover:text-primary-container font-label"
                >
                  View All Tracked Predictions →
                </button>
              </div>
            </div>
          )}

          {/* ML Info */}
          <div className="px-4">
            <div className="bg-secondary-container/30 rounded-xl p-4 border border-secondary/20">
              <div className="flex items-center gap-2 mb-2">
                <Sparkles size={18} className="text-secondary" />
                <span className="text-sm font-label font-medium text-on-surface">Powered by Deep Matrix</span>
              </div>
              <p className="text-xs text-on-surface-variant font-body">
                This forecast analyzes 2,584 astrological features including planetary positions,
                aspects, yogas, dashas, and transits using machine learning models trained on
                thousands of verified life events.
              </p>
            </div>
          </div>
        </>
      ) : null}

      {/* Selected Window Modal */}
      {selectedWindow && (
        <div className="fixed inset-0 bg-on-surface/80 z-50 flex items-end sm:items-center justify-center p-4">
          <div className="w-full max-w-lg max-h-[80vh] overflow-y-auto">
            <WindowDetail
              window={selectedWindow}
              onTrack={() => {
                handleTrackWindow(selectedWindow);
                setSelectedWindow(null);
              }}
              onClose={() => setSelectedWindow(null)}
            />
          </div>
        </div>
      )}
    </div>
  );
}
