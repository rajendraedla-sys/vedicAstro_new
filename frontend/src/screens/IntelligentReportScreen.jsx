/**
 * Intelligent Report Screen V2
 * ============================
 *
 * Displays the comprehensive horoscope report with:
 * - Past/Present/Future temporal sections in each chapter
 * - MD-AD-PAD dasha context with dates
 * - Name-Nakshatra correlation analysis
 * - Tattva/Ayurvedic health visualization
 * - Confidence meters and rule citations
 */

import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useStore } from '../store';
import {
  TemporalChapterCard,
  DashaBadge,
  ConfidenceMeter,
  ElementBalanceChart,
  DoshaBalance,
  NameAnalysisCard
} from '../components/TemporalChapterCard';

// API base
const API_BASE = '';

export default function IntelligentReportScreen() {
  const navigate = useNavigate();
  const { sessionId, chartDigest, birthData } = useStore();

  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [progressMessage, setProgressMessage] = useState('');
  const [activeTab, setActiveTab] = useState('chapters');
  const [useWebSocket, setUseWebSocket] = useState(true);
  const wsRef = useRef(null);

  // Topics to include
  const [selectedTopics, setSelectedTopics] = useState([
    'marriage', 'career', 'wealth', 'health', 'children'
  ]);

  useEffect(() => {
    if (sessionId && chartDigest) {
      if (useWebSocket) {
        generateReportViaWebSocket();
      } else {
        generateReport();
      }
    }
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [sessionId]);

  const generateReportViaWebSocket = () => {
    setLoading(true);
    setProgress(0);
    setProgressMessage('Connecting...');
    setReport(null);

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/horoscope/report`;

    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    const partialReport = {
      chapters: [],
      life_context: null,
      dasha_analysis: null,
      name_analysis: null,
      tattva_health: null
    };

    ws.onopen = () => {
      ws.send(JSON.stringify({
        type: 'generate',
        chart_digest: chartDigest,
        dob: birthData?.dob || '1990-01-01',
        name: birthData?.name || 'Native',
        gender: birthData?.gender,
        culture: 'indian',
        topics: selectedTopics,
        include_name_analysis: true,
        include_tattva_health: true,
        father_name: birthData?.father_name,
        mother_name: birthData?.mother_name,
        spouse_name: birthData?.spouse_name
      }));
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      switch (data.type) {
        case 'start':
          setProgressMessage(`Starting... ${data.total_chapters} chapters`);
          break;

        case 'progress':
          setProgress(data.percent);
          setProgressMessage(data.message);
          break;

        case 'analysis':
          if (data.name === 'life_context') {
            partialReport.life_context = data.data;
          } else if (data.name === 'dasha_analysis') {
            partialReport.dasha_analysis = data.data;
          } else if (data.name === 'name_analysis') {
            partialReport.name_analysis = data.data;
          } else if (data.name === 'tattva_health') {
            partialReport.tattva_health = data.data;
          }
          setReport({ ...partialReport });
          break;

        case 'chapter_complete':
          partialReport.chapters.push(data.chapter);
          setReport({ ...partialReport });
          break;

        case 'complete':
          partialReport.overall_confidence = data.overall_confidence;
          partialReport.features_used = data.features_used;
          setReport({ ...partialReport });
          setLoading(false);
          setProgress(100);
          setProgressMessage('Complete!');
          break;

        case 'error':
          console.error('WebSocket error:', data.message);
          setProgressMessage(`Error: ${data.message}`);
          setLoading(false);
          // Fallback to REST API
          generateReport();
          break;
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      setUseWebSocket(false);
      generateReport();
    };

    ws.onclose = () => {
      wsRef.current = null;
    };
  };

  const generateReport = async () => {
    setLoading(true);
    setProgress(10);
    setProgressMessage('Generating report...');

    try {
      const response = await fetch(`${API_BASE}/api/horoscope/report/intelligent/v2`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chart_digest: chartDigest,
          dob: birthData?.dob || '1990-01-01',
          name: birthData?.name || 'Native',
          session_id: sessionId,
          gender: birthData?.gender,
          culture: 'indian',
          include_past_validation: true,
          include_name_analysis: true,
          include_tattva_health: true,
          include_temporal_sections: true,
          topics: selectedTopics
        })
      });

      const data = await response.json();
      setReport(data);
      setProgress(100);
      setProgressMessage('Complete!');
    } catch (err) {
      console.error('Failed to generate report:', err);
      setProgressMessage('Failed to generate report');
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: 'chapters', name: 'Chapters', icon: '📖' },
    { id: 'health', name: 'Health', icon: '🏥' },
    { id: 'name', name: 'Name', icon: '📛' },
    { id: 'validation', name: 'Validation', icon: '✓' }
  ];

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-xl font-semibold">Intelligent Horoscope Report</h1>
              <p className="text-sm text-gray-400">
                {report?.name || birthData?.name || 'Native'} - V2 with Temporal Analysis
              </p>
            </div>
            <button
              onClick={() => navigate(-1)}
              className="px-4 py-2 text-gray-400 hover:text-white"
            >
              Back
            </button>
          </div>

          {/* Progress Bar */}
          {loading && (
            <div className="mt-4">
              <div className="flex items-center justify-between text-sm text-gray-400 mb-1">
                <span>{progressMessage}</span>
                <span>{progress}%</span>
              </div>
              <div className="w-full h-2 bg-gray-700 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-orange-500 to-yellow-500 transition-all duration-300"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          )}
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-8">
        {/* Overview Cards */}
        {report && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            {/* Life Context */}
            {report.life_context && (
              <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                <h3 className="text-lg font-medium mb-3 flex items-center">
                  <span className="mr-2">👤</span>
                  Life Context
                </h3>
                <div className="space-y-2 text-sm">
                  <p>
                    <span className="text-gray-400">Age:</span>
                    <span className="ml-2 text-white">{report.life_context.age} years</span>
                  </p>
                  <p>
                    <span className="text-gray-400">Life Stage:</span>
                    <span className="ml-2 text-orange-400 capitalize">
                      {report.life_context.life_stage?.replace('_', ' ')}
                    </span>
                  </p>
                  {report.life_context.primary_concerns?.length > 0 && (
                    <div>
                      <span className="text-gray-400">Focus Areas:</span>
                      <div className="flex flex-wrap gap-1 mt-1">
                        {report.life_context.primary_concerns.map((c, i) => (
                          <span key={i} className="px-2 py-0.5 bg-gray-700 rounded text-xs capitalize">
                            {c}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Dasha Analysis */}
            {report.dasha_analysis && (
              <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                <h3 className="text-lg font-medium mb-3 flex items-center">
                  <span className="mr-2">🕐</span>
                  Current Dasha
                </h3>
                <div className="space-y-3">
                  <DashaBadge dashaContext={report.dasha_analysis} />
                  <div className="text-sm space-y-1">
                    <p>
                      <span className="text-gray-400">Mahadasha:</span>
                      <span className="ml-2 text-orange-400">{report.dasha_analysis.current_mahadasha}</span>
                      <span className="text-gray-500 ml-1">
                        ({report.dasha_analysis.md_remaining_years?.toFixed(1)} years left)
                      </span>
                    </p>
                    <p>
                      <span className="text-gray-400">Antardasha:</span>
                      <span className="ml-2 text-yellow-400">{report.dasha_analysis.current_antardasha}</span>
                    </p>
                    {report.dasha_analysis.current_pratyantardasha && (
                      <p>
                        <span className="text-gray-400">Pratyantardasha:</span>
                        <span className="ml-2 text-green-400">{report.dasha_analysis.current_pratyantardasha}</span>
                      </p>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* Overall Confidence */}
            <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
              <h3 className="text-lg font-medium mb-3 flex items-center">
                <span className="mr-2">📊</span>
                Report Confidence
              </h3>
              <div className="flex items-center justify-center py-4">
                <div className="text-center">
                  <div className="text-4xl font-bold text-orange-400">
                    {Math.round((report.overall_confidence || 0.7) * 100)}%
                  </div>
                  <p className="text-sm text-gray-400 mt-1">Overall Confidence</p>
                </div>
              </div>
              <div className="text-xs text-gray-500 text-center">
                Based on {report.chapters?.length || 0} chapters, {report.summary?.sources_used?.length || 4} sources
              </div>
            </div>
          </div>
        )}

        {/* Tab Navigation */}
        <div className="flex space-x-2 border-b border-gray-700 mb-6">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                activeTab === tab.id
                  ? 'border-orange-500 text-orange-400'
                  : 'border-transparent text-gray-400 hover:text-gray-200'
              }`}
            >
              <span className="mr-2">{tab.icon}</span>
              {tab.name}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        <div>
          {/* Chapters Tab */}
          {activeTab === 'chapters' && (
            <div className="space-y-4">
              {report?.chapters?.map((chapter, idx) => (
                <TemporalChapterCard
                  key={idx}
                  chapter={chapter}
                  defaultExpanded={idx === 0}
                />
              ))}
              {(!report?.chapters || report.chapters.length === 0) && !loading && (
                <p className="text-center text-gray-500 py-8">
                  No chapters generated yet
                </p>
              )}
            </div>
          )}

          {/* Health Tab */}
          {activeTab === 'health' && report?.tattva_health && (
            <div className="space-y-6">
              <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                <h3 className="text-lg font-medium mb-4 flex items-center">
                  <span className="mr-2">⚖️</span>
                  Pancha Tattva (Five Elements)
                </h3>
                <ElementBalanceChart distribution={report.tattva_health.element_distribution} />
                {report.tattva_health.dominant_element && (
                  <p className="mt-4 text-sm text-gray-400">
                    Dominant element: <span className="text-orange-400">{report.tattva_health.dominant_element}</span>
                  </p>
                )}
              </div>

              <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                <h3 className="text-lg font-medium mb-4 flex items-center">
                  <span className="mr-2">🧬</span>
                  Tridosha Balance
                </h3>
                <DoshaBalance doshaData={report.tattva_health.dosha_balance} />
              </div>

              {report.tattva_health.health_predictions && (
                <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                  <h3 className="text-lg font-medium mb-4 flex items-center">
                    <span className="mr-2">🩺</span>
                    Health Insights
                  </h3>
                  <div className="text-sm text-gray-300 whitespace-pre-wrap">
                    {typeof report.tattva_health.health_predictions === 'string'
                      ? report.tattva_health.health_predictions
                      : JSON.stringify(report.tattva_health.health_predictions, null, 2)}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Name Tab */}
          {activeTab === 'name' && report?.name_analysis && (
            <NameAnalysisCard nameAnalysis={report.name_analysis} />
          )}

          {/* Validation Tab */}
          {activeTab === 'validation' && (
            <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
              <h3 className="text-lg font-medium mb-4 flex items-center">
                <span className="mr-2">✓</span>
                Retrospective Validation
              </h3>
              {report?.retrospective_validation ? (
                <div className="space-y-4">
                  <div className="grid grid-cols-3 gap-4 text-center">
                    <div className="p-4 bg-gray-750 rounded-lg">
                      <div className="text-2xl font-bold text-white">
                        {report.retrospective_validation.total_events}
                      </div>
                      <div className="text-sm text-gray-400">Total Events</div>
                    </div>
                    <div className="p-4 bg-green-900/30 rounded-lg">
                      <div className="text-2xl font-bold text-green-400">
                        {report.retrospective_validation.validated_events}
                      </div>
                      <div className="text-sm text-gray-400">Validated</div>
                    </div>
                    <div className="p-4 bg-orange-900/30 rounded-lg">
                      <div className="text-2xl font-bold text-orange-400">
                        +{(report.retrospective_validation.confidence_adjustment || 0).toFixed(1)}%
                      </div>
                      <div className="text-sm text-gray-400">Trust Boost</div>
                    </div>
                  </div>

                  {report.retrospective_validation.events?.length > 0 && (
                    <div className="space-y-2">
                      <h4 className="text-sm font-medium text-gray-400">Recent Events</h4>
                      {report.retrospective_validation.events.slice(0, 5).map((event, idx) => (
                        <div key={idx} className="flex items-center justify-between p-3 bg-gray-750 rounded-lg">
                          <div>
                            <span className="capitalize text-white">{event.category?.replace('_', ' ')}</span>
                            <span className="text-gray-500 text-sm ml-2">age {event.age}</span>
                          </div>
                          <div className="flex items-center space-x-2">
                            <span className="text-sm text-gray-400">{event.dasha}</span>
                            <span className={`px-2 py-0.5 rounded text-xs ${
                              event.match_strength === 'strong' ? 'bg-green-900 text-green-400' :
                              event.match_strength === 'moderate' ? 'bg-yellow-900 text-yellow-400' :
                              'bg-gray-700 text-gray-400'
                            }`}>
                              {event.match_strength}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <div className="text-center py-8">
                  <p className="text-gray-400 mb-4">No validation data yet</p>
                  <button
                    onClick={() => navigate('/retrospective')}
                    className="px-4 py-2 bg-orange-600 hover:bg-orange-700 rounded-lg text-white"
                  >
                    Start Validation
                  </button>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Actions */}
        <div className="mt-8 flex justify-between items-center">
          <button
            onClick={() => navigate('/retrospective')}
            className="px-6 py-3 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition-colors"
          >
            Validate Events
          </button>
          <button
            onClick={useWebSocket ? generateReportViaWebSocket : generateReport}
            disabled={loading}
            className="px-6 py-3 bg-orange-600 hover:bg-orange-700 text-white rounded-lg disabled:opacity-50 transition-colors"
          >
            {loading ? 'Generating...' : 'Regenerate Report'}
          </button>
        </div>
      </main>
    </div>
  );
}
