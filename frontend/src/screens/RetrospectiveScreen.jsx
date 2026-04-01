/**
 * Retrospective Validation Screen
 * ================================
 *
 * Allows users to submit past life events for validation against their chart.
 * Events are validated against dasha periods to build trust and validate rules.
 *
 * Features:
 * - Timeline view with age markers
 * - Event category selection
 * - Real-time validation feedback
 * - Cumulative trust score
 * - Summary of validated events
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useStore } from '../store';
import {
  EventTimelineForm,
  TimelineMarker,
  ValidationResultCard
} from '../components/EventTimelineForm';
import {
  submitRetrospectiveEvent,
  getRetrospectiveSummary,
  getEventCategoriesRetro,
  getDashaAtAge,
  clearRetrospectiveSession
} from '../lib/api';

export default function RetrospectiveScreen() {
  const navigate = useNavigate();
  const { sessionId, chartDigest, birthData } = useStore();

  const [summary, setSummary] = useState(null);
  const [validationResults, setValidationResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showForm, setShowForm] = useState(true);
  const [categories, setCategories] = useState([]);
  const [previewDasha, setPreviewDasha] = useState(null);

  // Calculate birth year and current age
  const birthYear = birthData?.dob
    ? new Date(birthData.dob).getFullYear()
    : 1980;
  const currentAge = birthData?.dob
    ? Math.floor((new Date() - new Date(birthData.dob)) / (365.25 * 24 * 60 * 60 * 1000))
    : 45;

  useEffect(() => {
    loadSummary();
    loadCategories();
  }, [sessionId]);

  const loadSummary = async () => {
    if (!sessionId) return;
    try {
      const data = await getRetrospectiveSummary(sessionId);
      setSummary(data);
    } catch (err) {
      console.error('Failed to load summary:', err);
    }
  };

  const loadCategories = async () => {
    try {
      const data = await getEventCategoriesRetro();
      setCategories(data.categories || []);
    } catch (err) {
      console.error('Failed to load categories:', err);
    }
  };

  const handlePreviewDasha = async (age) => {
    if (!sessionId || !age) return;
    try {
      const data = await getDashaAtAge(sessionId, age);
      setPreviewDasha(data);
    } catch (err) {
      console.error('Failed to preview dasha:', err);
    }
  };

  const handleSubmitEvent = async (eventData) => {
    setLoading(true);
    try {
      const result = await submitRetrospectiveEvent({
        session_id: sessionId,
        ...eventData
      });

      // Add to results
      setValidationResults(prev => [result, ...prev]);

      // Reload summary
      await loadSummary();

      // Hide form temporarily to show result
      setShowForm(false);
      setTimeout(() => setShowForm(true), 2000);

    } catch (err) {
      console.error('Failed to validate event:', err);
      alert('Failed to validate event: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleClearSession = async () => {
    if (!confirm('Clear all validated events? This cannot be undone.')) return;
    try {
      await clearRetrospectiveSession(sessionId);
      setValidationResults([]);
      setSummary(null);
      await loadSummary();
    } catch (err) {
      console.error('Failed to clear session:', err);
    }
  };

  // Map validation results to timeline events
  const timelineEvents = (summary?.events || validationResults).map(e => ({
    age: e.age || e.age_at_event,
    category: e.category || e.event_category,
    validated: e.match_strength === 'strong' || e.match_strength === 'perfect',
    contradicted: e.match_strength === 'mismatch'
  }));

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700">
        <div className="max-w-4xl mx-auto px-4 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-xl font-semibold">Retrospective Validation</h1>
            <p className="text-sm text-gray-400">Validate past events against your chart</p>
          </div>
          <button
            onClick={() => navigate(-1)}
            className="px-4 py-2 text-gray-400 hover:text-white"
          >
            Back
          </button>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-8 space-y-8">
        {/* Trust Score Card */}
        {summary && (
          <div className="bg-gradient-to-r from-orange-900/30 to-gray-800/50 rounded-xl p-6 border border-orange-800/30">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-medium text-orange-300">Validation Trust Score</h2>
                <p className="text-3xl font-bold text-white mt-2">
                  {summary.current_trust_score?.toFixed(1) || '35.0'}%
                </p>
              </div>
              <div className="text-right text-sm text-gray-400">
                <p>{summary.total_events || 0} events validated</p>
                <p className="text-green-400">+{summary.validated_events || 0} confirmed</p>
                {summary.contradicted_events > 0 && (
                  <p className="text-red-400">{summary.contradicted_events} mismatches</p>
                )}
              </div>
            </div>

            {/* Progress bar */}
            <div className="mt-4">
              <div className="w-full h-2 bg-gray-700 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-orange-500 to-yellow-500 transition-all duration-500"
                  style={{ width: `${summary.current_trust_score || 35}%` }}
                />
              </div>
              <div className="flex justify-between text-xs text-gray-500 mt-1">
                <span>0%</span>
                <span>65% threshold</span>
                <span>100%</span>
              </div>
            </div>
          </div>
        )}

        {/* Timeline */}
        <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
          <h3 className="text-lg font-medium mb-4">Your Life Timeline</h3>
          <TimelineMarker
            birthYear={birthYear}
            currentAge={currentAge}
            events={timelineEvents}
          />
          <p className="mt-4 text-sm text-gray-500 text-center">
            Click on events to see dasha period details
          </p>
        </div>

        {/* Recent Validations */}
        {validationResults.length > 0 && (
          <div className="space-y-3">
            <h3 className="text-lg font-medium">Recent Validations</h3>
            {validationResults.slice(0, 5).map((result, idx) => (
              <ValidationResultCard
                key={idx}
                result={result}
                onDismiss={() => setValidationResults(prev => prev.filter((_, i) => i !== idx))}
              />
            ))}
          </div>
        )}

        {/* Event Form */}
        <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
          <h3 className="text-lg font-medium mb-4">Add Past Event</h3>
          <p className="text-sm text-gray-400 mb-6">
            Share significant life events to validate against your dasha timeline.
            Higher matches increase your trust score.
          </p>

          {showForm ? (
            <EventTimelineForm
              birthYear={birthYear}
              currentAge={currentAge}
              onSubmit={handleSubmitEvent}
              loading={loading}
            />
          ) : (
            <div className="text-center py-8">
              <div className="text-4xl mb-2">
                {validationResults[0]?.match_strength === 'strong' ? '✓' : '~'}
              </div>
              <p className="text-gray-400">Event validated!</p>
            </div>
          )}
        </div>

        {/* Dasha Preview */}
        {previewDasha && (
          <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
            <h4 className="text-sm font-medium text-gray-400 mb-2">Dasha at Age {previewDasha.age}</h4>
            <p className="text-xl font-semibold text-orange-400">
              {previewDasha.dasha_period}
            </p>
          </div>
        )}

        {/* Category Summary */}
        {summary?.category_breakdown && Object.keys(summary.category_breakdown).length > 0 && (
          <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
            <h3 className="text-lg font-medium mb-4">Events by Category</h3>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              {Object.entries(summary.category_breakdown).map(([cat, count]) => (
                <div
                  key={cat}
                  className="p-3 bg-gray-700/50 rounded-lg text-center"
                >
                  <p className="text-2xl font-bold text-orange-400">{count}</p>
                  <p className="text-xs text-gray-400 capitalize">{cat.replace('_', ' ')}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Instructions */}
        <div className="bg-gray-800/50 rounded-xl p-6 border border-gray-700">
          <h3 className="text-lg font-medium mb-3">How It Works</h3>
          <ol className="space-y-2 text-sm text-gray-400">
            <li className="flex items-start">
              <span className="text-orange-400 mr-2">1.</span>
              Select the type of life event that occurred
            </li>
            <li className="flex items-start">
              <span className="text-orange-400 mr-2">2.</span>
              Enter when it happened (year or age)
            </li>
            <li className="flex items-start">
              <span className="text-orange-400 mr-2">3.</span>
              We check which dasha was running at that time
            </li>
            <li className="flex items-start">
              <span className="text-orange-400 mr-2">4.</span>
              If the dasha aligns with classical rules for that event, trust increases
            </li>
            <li className="flex items-start">
              <span className="text-orange-400 mr-2">5.</span>
              Higher trust unlocks more specific predictions
            </li>
          </ol>
        </div>

        {/* Actions */}
        <div className="flex justify-between items-center">
          <button
            onClick={() => navigate('/oracle')}
            className="px-6 py-3 bg-orange-600 hover:bg-orange-700 text-white rounded-lg transition-colors"
          >
            Continue to Oracle
          </button>

          {summary?.total_events > 0 && (
            <button
              onClick={handleClearSession}
              className="px-4 py-2 text-red-400 hover:text-red-300 text-sm"
            >
              Clear All Events
            </button>
          )}
        </div>
      </main>
    </div>
  );
}
