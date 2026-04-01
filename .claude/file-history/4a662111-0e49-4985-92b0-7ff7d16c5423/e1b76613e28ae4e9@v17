import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { useStore } from '../store'
import { Star, ArrowRight, Fingerprint, TrendingUp, FileText, Download, Loader2, ChevronDown, ChevronUp, BookOpen, CheckCircle, Pencil, RefreshCw } from 'lucide-react'
import ChartVisualization from '../components/ChartVisualization'
import BTRChatInterface from '../components/BTRChatInterface'
import ResearchValidation from '../components/ResearchValidation'
import VedicLoader from '../components/VedicLoader'
import { GaneshaWatermark, OmIcon } from '../components/VedicTheme'
import { LANGUAGES, getLang, setLang } from '../lib/translations'
import ReactMarkdown from 'react-markdown'

// Styled markdown components for rich rendering
const MarkdownComponents = {
  h1: ({children}) => <h1 className="text-lg font-bold text-on-surface mb-2">{children}</h1>,
  h2: ({children}) => <h2 className="text-base font-semibold text-on-surface mb-2 mt-3">{children}</h2>,
  h3: ({children}) => <h3 className="text-sm font-semibold text-primary mb-1 mt-2">{children}</h3>,
  h4: ({children}) => <h4 className="text-xs font-semibold text-on-surface-variant mb-1 mt-2">{children}</h4>,
  p: ({children}) => <p className="text-sm text-on-surface-variant leading-relaxed mb-2">{children}</p>,
  ul: ({children}) => <ul className="list-disc list-inside text-sm text-on-surface-variant mb-2 space-y-1">{children}</ul>,
  ol: ({children}) => <ol className="list-decimal list-inside text-sm text-on-surface-variant mb-2 space-y-1">{children}</ol>,
  li: ({children}) => <li className="text-sm text-on-surface-variant">{children}</li>,
  strong: ({children}) => <strong className="font-semibold text-on-surface">{children}</strong>,
  em: ({children}) => <em className="italic text-primary">{children}</em>,
  table: ({children}) => <div className="overflow-x-auto my-2"><table className="min-w-full text-xs border border-outline-variant/30 rounded-lg overflow-hidden">{children}</table></div>,
  thead: ({children}) => <thead className="bg-primary-container/20">{children}</thead>,
  tbody: ({children}) => <tbody className="divide-y divide-outline-variant/20">{children}</tbody>,
  tr: ({children}) => <tr className="hover:bg-surface-container/50">{children}</tr>,
  th: ({children}) => <th className="px-2 py-1.5 text-left font-semibold text-primary text-xs">{children}</th>,
  td: ({children}) => <td className="px-2 py-1.5 text-on-surface-variant text-xs">{children}</td>,
  blockquote: ({children}) => <blockquote className="border-l-3 border-primary pl-3 italic text-on-surface-variant/80 my-2">{children}</blockquote>,
  code: ({children}) => <code className="bg-surface-container px-1 py-0.5 rounded text-xs font-mono text-primary">{children}</code>,
  hr: () => <hr className="my-3 border-outline-variant/30" />,
}

const PLANET_COLORS = {
  Sun: '#B8860B', Moon: '#78716c', Mars: '#8C250A', Mercury: '#2E7D32',
  Jupiter: '#6B21A8', Venus: '#C2185B', Saturn: '#455A64', Rahu: '#1A237E', Ketu: '#E65100'
}

const PLANET_MEANINGS = {
  Sun: 'Soul, authority, career, vitality, father',
  Moon: 'Mind, emotions, mother, public life',
  Mars: 'Energy, courage, property, siblings',
  Mercury: 'Intellect, communication, business',
  Jupiter: 'Wisdom, wealth, children, teachers',
  Venus: 'Relationships, arts, luxury, spouse',
  Saturn: 'Discipline, delays, karma, longevity',
  Rahu: 'Obsession, technology, foreign elements',
  Ketu: 'Spirituality, past karma, liberation'
}

function SaveWithEmail({ sessionId, name }) {
  const [email, setEmail] = useState('')
  const [saved, setSaved] = useState(false)
  const [show, setShow] = useState(true)

  if (!show || saved) {
    return saved ? (
      <div className="mb-4 p-2 bg-tertiary-container/20 rounded-lg text-center">
        <p className="text-xs text-tertiary font-label">Chart saved to {email}</p>
      </div>
    ) : null
  }

  return (
    <div className="mb-4 p-3 bg-surface-container-low rounded-xl border border-outline-variant/20 shadow-card">
      <div className="flex items-center justify-between mb-2">
        <p className="text-xs font-label font-medium text-on-surface">Save your chart for any device</p>
        <button onClick={() => setShow(false)} className="text-[10px] text-on-surface-variant">Skip</button>
      </div>
      <div className="flex gap-2">
        <input
          type="email"
          placeholder="your@email.com"
          value={email}
          onChange={e => setEmail(e.target.value)}
          className="flex-1 text-xs px-3 py-2 bg-surface-container border border-outline-variant/30 rounded-lg text-on-surface font-body"
        />
        <button
          onClick={async () => {
            if (!email || !email.includes('@')) return
            try {
              const { authLinkEmail } = await import('../lib/api')
              await authLinkEmail({ email, session_id: sessionId, name })
              setSaved(true)
            } catch(e) { console.error(e) }
          }}
          className="px-3 py-2 bg-primary text-on-primary text-xs rounded-lg font-label font-medium"
        >
          Save
        </button>
      </div>
    </div>
  )
}


export default function ChartScreen() {
  const navigate = useNavigate()
  const { chartDigest, hasChart, trustScore, birthData, isRectified, btrResult, setBTRResult, applyRectification, researchFindings, setResearchFindings } = useStore()
  const [selectedPlanet, setSelectedPlanet] = useState(null)
  const [report, setReport] = useState(null)
  const [isLoadingReport, setIsLoadingReport] = useState(false)
  const [reportPhase, setReportPhase] = useState('')
  const [reportError, setReportError] = useState(null)
  const [expandedChapter, setExpandedChapter] = useState(null)
  const [chartType, setChartType] = useState('D1')
  const [showBTR, setShowBTR] = useState(false)
  const [btrDone, setBtrDone] = useState(false)
  const [lang, setLangState] = useState(getLang())
  const reportRef = useRef(null)
  const reportTriggered = useRef(false)

  // Report generation moved to /reports screen to avoid competing LLM calls
  // ChartScreen now shows only chart visualization + planet data (no LLM)

  // Auto-fetch dasha table + research findings (with timing)
  useEffect(() => {
    if (chartDigest && hasChart && !researchFindings) {
      const dob = birthData?.dob || chartDigest?.dob || ''
      import('../lib/api').then(async ({ analyzeResearch, getDashaTable }) => {
        // Step 1: Get full dasha table (needed for timing predictions)
        let enrichedChart = { ...chartDigest }
        try {
          const dashaData = await getDashaTable({ chart_data: chartDigest, dob })
          if (dashaData?.dasha_table) {
            enrichedChart.dasha_table = dashaData.dasha_table
          }
        } catch { /* proceed without dasha table */ }

        // Step 2: Analyze with enriched chart (includes timing windows)
        try {
          const findings = await analyzeResearch({
            chart_data: enrichedChart,
            dob,
            gender: birthData?.gender,
          })
          setResearchFindings(findings)
        } catch { /* ignore */ }
      })
    }
  }, [chartDigest, hasChart])

  // Generate full chart analysis report with progressive reveal
  const generateReport = async () => {
    if (!chartDigest) return
    setIsLoadingReport(true)
    setReportError(null)
    setReportPhase('scaffolding')

    try {
      const apiUrl = import.meta.env.VITE_API_URL || ''
      const dob = chartDigest.dob || new Date().toISOString().split('T')[0]
      const name = chartDigest.name || 'Native'

      // PHASE 1: Show instant scaffolding from chart data (0 seconds)
      // Build scaffolding from what we already have
      const scaffolding = {
        lagna: chartDigest.lagna || chartDigest.ascendant,
        moon_sign: chartDigest.planets?.Moon?.sign,
        sun_sign: chartDigest.planets?.Sun?.sign,
        nakshatra: chartDigest.moon_nakshatra || chartDigest.planets?.Moon?.nakshatra,
        planets: chartDigest.planets,
        active_dasha: chartDigest.active_dasha,
        yogas: chartDigest.yogas || [],
        report_type: 'scaffolding',
        _scaffolding: true,
      }
      setReport(scaffolding)
      setReportPhase('scaffolding')

      // Dasha table fetching moved to /reports screen

      // PHASE 3: Generate full intelligent report (LLM — takes 30-120s)
      setReportPhase('chapters')
      let response = await fetch(`${apiUrl}/api/horoscope/report/intelligent/v2`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chart_digest: chartDigest, dob, name,
          gender: chartDigest.gender || null, culture: 'indian',
          include_temporal_sections: true, include_name_analysis: true,
          include_tattva_health: true,
          topics: ['career', 'marriage', 'wealth', 'health', 'children']
        })
      })

      // Fallbacks
      if (!response.ok) {
        response = await fetch(`${apiUrl}/api/horoscope/report/enhanced`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ chart_digest: chartDigest, dob, name })
        })
      }
      if (!response.ok) {
        response = await fetch(`${apiUrl}/api/horoscope/report`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ chart_digest: chartDigest, dob, name })
        })
      }

      if (!response.ok) {
        throw new Error('Failed to generate report')
      }

      const data = await response.json()
      setReport(data)
      setReportPhase('done')
    } catch (err) {
      console.error('Report generation error:', err)
      setReportError(err.message || 'Failed to generate report')
    } finally {
      setIsLoadingReport(false)
    }
  }

  // Export report to PDF using browser print
  const exportToPDF = () => {
    if (!report) return

    // Create a new window with print-friendly content
    const printWindow = window.open('', '_blank')
    if (!printWindow) {
      alert('Please allow popups to export PDF')
      return
    }

    const { lagna, moon_sign, sun_sign, nakshatra, chapters = [], intelligent_chapters = [] } = report
    // Use intelligent chapters (V2 with LLM narratives) if available, otherwise fall back to base chapters
    const displayChapters = intelligent_chapters.length > 0 ? intelligent_chapters : chapters
    const isIntelligentReport = intelligent_chapters.length > 0

    printWindow.document.write(`
      <!DOCTYPE html>
      <html>
      <head>
        <title>Horoscope Report - ${lagna} Lagna</title>
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Noto+Serif:wght@400;700&family=Inter:wght@400;500;600&display=swap');

          * { box-sizing: border-box; margin: 0; padding: 0; }

          body {
            font-family: 'Inter', sans-serif;
            line-height: 1.6;
            color: #1a1a1a;
            padding: 40px;
            max-width: 800px;
            margin: 0 auto;
          }

          h1 {
            font-family: 'Noto Serif', serif;
            font-size: 28px;
            color: #1a1a1a;
            border-bottom: 2px solid #6750A4;
            padding-bottom: 12px;
            margin-bottom: 24px;
          }

          .meta {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
            margin-bottom: 32px;
            padding: 20px;
            background: #f8f6ff;
            border-radius: 8px;
          }

          .meta-item {
            font-size: 14px;
          }

          .meta-item label {
            font-weight: 600;
            color: #6750A4;
            display: block;
            margin-bottom: 4px;
          }

          .chapter {
            margin-bottom: 28px;
            page-break-inside: avoid;
          }

          .chapter h2 {
            font-family: 'Noto Serif', serif;
            font-size: 18px;
            color: #6750A4;
            margin-bottom: 12px;
            display: flex;
            align-items: center;
            gap: 8px;
          }

          .chapter-number {
            background: #6750A4;
            color: white;
            width: 28px;
            height: 28px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 14px;
            font-weight: 600;
          }

          .chapter-content {
            font-size: 14px;
            color: #333;
            margin-bottom: 12px;
          }

          .key-points {
            background: #fef7e0;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 12px;
          }

          .key-points h4 {
            font-size: 12px;
            color: #856404;
            margin-bottom: 8px;
          }

          .key-points ul {
            margin: 0;
            padding-left: 20px;
            font-size: 13px;
          }

          .rules {
            font-size: 11px;
            color: #666;
            font-style: italic;
          }

          .confidence {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
          }

          .confidence.high { background: #d4edda; color: #155724; }
          .confidence.medium { background: #fff3cd; color: #856404; }
          .confidence.low { background: #f8d7da; color: #721c24; }

          .section {
            margin-bottom: 12px;
            padding: 10px 14px;
            border-radius: 6px;
            background: #f9f9f9;
          }

          .section h4 {
            font-size: 11px;
            color: #6750A4;
            text-transform: uppercase;
            margin-bottom: 6px;
            letter-spacing: 0.5px;
          }

          .section p {
            font-size: 13px;
            color: #333;
          }

          .section.influence { background: #f0e6ff; border-left: 3px solid #6750A4; }
          .section.ml { background: #e8f5e9; border-left: 3px solid #2e7d32; }
          .section.nadi { background: #fff8e1; border-left: 3px solid #f57c00; }
          .section.timing { background: #e3f2fd; border-left: 3px solid #1976d2; }

          .comparison {
            margin-top: 12px;
            padding: 10px;
            background: #fce4ec;
            border-radius: 6px;
            border-left: 3px solid #c2185b;
          }

          .comparison h4 {
            font-size: 10px;
            color: #c2185b;
            margin-bottom: 4px;
          }

          .comparison p {
            font-size: 12px;
            color: #666;
          }

          .comparison .note {
            font-size: 10px;
            color: #999;
          }

          .confidence-bar {
            margin-top: 12px;
            display: flex;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
          }

          .breakdown {
            font-size: 10px;
            color: #666;
          }

          .footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            font-size: 12px;
            color: #666;
            text-align: center;
          }

          @media print {
            body { padding: 20px; }
            .chapter { page-break-inside: avoid; }
          }
        </style>
      </head>
      <body>
        <h1>🌟 Vedic Horoscope Analysis</h1>

        <div class="meta">
          <div class="meta-item">
            <label>Lagna (Ascendant)</label>
            ${lagna || 'N/A'}
          </div>
          <div class="meta-item">
            <label>Moon Sign</label>
            ${moon_sign || 'N/A'}
          </div>
          <div class="meta-item">
            <label>Sun Sign</label>
            ${sun_sign || 'N/A'}
          </div>
          <div class="meta-item">
            <label>Nakshatra</label>
            ${nakshatra || 'N/A'}
          </div>
        </div>

        ${report.life_context ? `
        <div class="section" style="background: #e8f5e9; border-left: 4px solid #4caf50; margin-bottom: 20px; padding: 16px; border-radius: 8px;">
          <h3 style="color: #2e7d32; margin-bottom: 12px;">Life Context Analysis</h3>
          <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px;">
            <div><strong>Age:</strong> ${report.life_context.current_age} years</div>
            <div><strong>Life Stage:</strong> ${report.life_context.life_stage}</div>
            <div><strong>Gender:</strong> ${report.life_context.gender}</div>
          </div>
          <p style="margin-top: 12px;">${report.life_context.summary || ''}</p>
          <div style="margin-top: 8px;"><strong>Primary Focus:</strong> ${(report.life_context.primary_concerns || []).join(', ')}</div>
        </div>
        ` : ''}

        ${report.dasha_analysis ? `
        <div class="section" style="background: #fff3e0; border-left: 4px solid #ff9800; margin-bottom: 20px; padding: 16px; border-radius: 8px;">
          <h3 style="color: #e65100; margin-bottom: 12px;">Current Dasha Period: ${report.dasha_analysis.full_period || 'N/A'}</h3>
          <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; text-align: center;">
            <div style="background: #fff8e1; padding: 12px; border-radius: 6px;">
              <div style="font-size: 10px; color: #f57c00;">MAHADASHA</div>
              <div style="font-size: 18px; font-weight: bold;">${report.dasha_analysis.mahadasha?.lord || 'N/A'}</div>
              <div style="font-size: 11px;">${(report.dasha_analysis.mahadasha?.years_remaining || 0).toFixed(1)} years remaining</div>
            </div>
            <div style="background: #fff8e1; padding: 12px; border-radius: 6px;">
              <div style="font-size: 10px; color: #f57c00;">ANTARDASHA</div>
              <div style="font-size: 18px; font-weight: bold;">${report.dasha_analysis.antardasha?.lord || 'N/A'}</div>
              <div style="font-size: 11px;">${report.dasha_analysis.antardasha?.months_remaining || 0} months remaining</div>
            </div>
            <div style="background: #fff8e1; padding: 12px; border-radius: 6px;">
              <div style="font-size: 10px; color: #f57c00;">PRATYANTARDASHA</div>
              <div style="font-size: 18px; font-weight: bold;">${report.dasha_analysis.pratyantardasha?.lord || 'N/A'}</div>
              <div style="font-size: 11px;">${report.dasha_analysis.pratyantardasha?.days_remaining || 0} days remaining</div>
            </div>
          </div>
        </div>
        ` : ''}

        ${report.event_timing && Object.keys(report.event_timing).length > 0 ? `
        <div class="section" style="background: #e3f2fd; border-left: 4px solid #2196f3; margin-bottom: 20px; padding: 16px; border-radius: 8px;">
          <h3 style="color: #1565c0; margin-bottom: 12px;">Life Event Timing Analysis</h3>
          ${Object.entries(report.event_timing).map(([event, analysis]) => `
            <div style="background: #f5f5f5; padding: 12px; border-radius: 6px; margin-bottom: 8px;">
              <div style="display: flex; justify-content: space-between; align-items: center;">
                <strong style="text-transform: capitalize;">${event}</strong>
                <span style="padding: 4px 8px; border-radius: 4px; font-size: 11px; background: ${
                  analysis.prediction === 'on_time' ? '#c8e6c9' :
                  analysis.prediction === 'delayed' ? '#fff9c4' :
                  '#bbdefb'
                };">${(analysis.prediction || '').replace(/_/g, ' ')}</span>
              </div>
              ${analysis.reasoning && analysis.reasoning[0] ? `<p style="font-size: 12px; margin-top: 8px;">${analysis.reasoning[0]}</p>` : ''}
              ${analysis.best_sub_period ? `<p style="font-size: 11px; color: #1976d2; margin-top: 4px;">Best period: ${analysis.best_sub_period}</p>` : ''}
            </div>
          `).join('')}
        </div>
        ` : ''}

        ${displayChapters.map(ch => {
          const conf = typeof ch.confidence === 'object'
            ? (ch.confidence.score ? ch.confidence.score * 100 : ch.confidence.overall || 50)
            : ((ch.confidence || 0.5) > 1 ? ch.confidence : ch.confidence * 100)

          // Check if this is an intelligent chapter with Past/Present/Future sections
          const hasTemporalSections = ch.past || ch.sections?.past
          const pastSection = ch.past || ch.sections?.past || {}
          const presentSection = ch.present || ch.sections?.present || {}
          const futureSection = ch.future || ch.sections?.future || {}

          return `
          <div class="chapter">
            <h2>
              <span class="chapter-number">${ch.chapter_number || ch.number || ''}</span>
              ${ch.title || 'Chapter'}
            </h2>

            ${ch.native_context ? `
              <div style="background: #f5f0ff; padding: 10px 14px; border-radius: 6px; margin-bottom: 12px; font-size: 13px; color: #5c4d7d;">
                <strong>Your Context:</strong> ${ch.native_context}
              </div>
            ` : ''}

            ${ch.dasha_context?.display || ch.dasha_context ? `
              <div style="background: #fff8e1; padding: 10px 14px; border-radius: 6px; margin-bottom: 12px; border-left: 3px solid #f9a825;">
                <strong style="color: #f57c00;">Current Period:</strong>
                <span style="font-size: 13px;">${typeof ch.dasha_context === 'string' ? ch.dasha_context : ch.dasha_context.display || ''}</span>
              </div>
            ` : ''}

            ${hasTemporalSections ? `
              <!-- PAST SECTION -->
              <div class="section" style="background: #fce4ec; border-left: 3px solid #e91e63;">
                <h4 style="color: #c2185b;">${pastSection.title || 'What Happened (Past)'}</h4>
                <div class="chapter-content" style="font-size: 13px; line-height: 1.7;">${pastSection.content || 'No past analysis available.'}</div>
              </div>

              <!-- PRESENT SECTION -->
              <div class="section" style="background: #e8f5e9; border-left: 3px solid #4caf50;">
                <h4 style="color: #2e7d32;">${presentSection.title || 'Current Situation (Present)'}</h4>
                <div class="chapter-content" style="font-size: 13px; line-height: 1.7;">${presentSection.content || 'No present analysis available.'}</div>
              </div>

              <!-- FUTURE SECTION -->
              <div class="section" style="background: #e3f2fd; border-left: 3px solid #2196f3;">
                <h4 style="color: #1565c0;">${futureSection.title || 'Timing Recommendation (Future)'}</h4>
                <div class="chapter-content" style="font-size: 13px; line-height: 1.7;">${futureSection.content || 'No future analysis available.'}</div>
              </div>
            ` : `
              <!-- Standard chapter content (fallback) -->
              <div class="section">
                <h4>Classical Analysis</h4>
                <div class="chapter-content">${ch.classical_analysis || ch.content || ''}</div>
              </div>
            `}

            ${ch.planetary_influence ? `
              <div class="section influence">
                <h4>Planetary Influence</h4>
                <p>${ch.planetary_influence}</p>
              </div>
            ` : ''}

            ${ch.ml_prediction ? `
              <div class="section ml">
                <h4>ML Prediction: ${Math.round(ch.ml_prediction.score)}%</h4>
                <p>Top factors: ${ch.ml_prediction.top_factors?.slice(0, 3).map(([f, p]) => f.replace(/_/g, ' ') + ' (' + Math.abs(p) + '%)').join(', ') || 'N/A'}</p>
              </div>
            ` : ''}

            ${ch.similar_charts ? `
              <div class="section nadi">
                <h4>Similar Charts (${ch.similar_charts.total_charts})</h4>
                <p>Pattern: ${ch.similar_charts.matching_pattern}</p>
                <p>${Math.round((ch.similar_charts.outcome_stats?.happy_outcome || 0.5) * 100)}% had positive outcomes</p>
              </div>
            ` : ''}

            ${ch.timing_analysis ? `
              <div class="section timing">
                <h4>Timing Window</h4>
                <p><strong>${ch.timing_analysis.window_start} → ${ch.timing_analysis.window_end}</strong></p>
                <p>(${ch.timing_analysis.layers_aligned}/6 layers aligned)</p>
              </div>
            ` : ''}

            ${ch.key_rules && ch.key_rules.length > 0 ? `
              <div class="key-points" style="background: #f3e5f5; border-left: 3px solid #9c27b0;">
                <h4 style="color: #7b1fa2;">Key Classical Rules</h4>
                <ul>
                  ${ch.key_rules.slice(0, 5).map(rule => '<li>' + rule + '</li>').join('')}
                </ul>
              </div>
            ` : ch.key_points && ch.key_points.length > 0 ? `
              <div class="key-points">
                <h4>Key Points</h4>
                <ul>
                  ${ch.key_points.map(kp => '<li>' + kp + '</li>').join('')}
                </ul>
              </div>
            ` : ''}

            ${ch.rule_synthesis ? `
              <div style="background: #fff3e0; padding: 10px 14px; border-radius: 6px; margin-top: 12px; font-size: 12px;">
                <strong style="color: #e65100;">Rule Synthesis:</strong>
                ${ch.rule_synthesis.balance === 'favorable' ? '✅' : ch.rule_synthesis.balance === 'challenging' ? '⚠️' : '⚖️'}
                ${ch.rule_synthesis.positive_count || 0} favorable, ${ch.rule_synthesis.challenging_count || 0} challenging indicators
              </div>
            ` : ''}

            ${ch.generic_comparison ? `
              <div class="comparison">
                <h4>vs Generic Astrology</h4>
                <p><em>"${ch.generic_comparison}"</em></p>
                <p class="note">(No reasoning, no ML, no timing, no confidence)</p>
              </div>
            ` : ''}

            <div class="confidence-bar">
              <span class="confidence ${conf >= 70 ? 'high' : conf >= 50 ? 'medium' : 'low'}">
                Overall: ${Math.round(conf)}%
              </span>
              ${ch.confidence_factors && ch.confidence_factors.length > 0 ? `
                <span class="breakdown">Based on: ${ch.confidence_factors.join(' + ')}</span>
              ` : typeof ch.confidence === 'object' && ch.confidence.rules ? `
                <span class="breakdown">
                  Rules: ${Math.round(ch.confidence.rules || 0)}% |
                  ML: ${Math.round(ch.confidence.ml || 0)}% |
                  Nadi: ${Math.round(ch.confidence.nadi || 0)}% |
                  Timing: ${Math.round(ch.confidence.timing || 0)}%
                </span>
              ` : ''}
            </div>
          </div>
        `}).join('')}

        <div class="footer">
          Generated by JyotishAI • ${new Date().toLocaleDateString()} • Based on 1,389 validated classical rules
        </div>
      </body>
      </html>
    `)

    printWindow.document.close()
    printWindow.focus()

    // Delay print to allow styles to load
    setTimeout(() => {
      printWindow.print()
    }, 500)
  }

  // Download as Markdown
  const downloadMarkdown = () => {
    if (!report) return

    const { lagna, moon_sign, sun_sign, nakshatra, chapters = [], summary } = report

    let md = `# Vedic Horoscope Analysis\n\n`
    md += `**Generated:** ${new Date().toLocaleDateString()}\n\n`
    md += `## Chart Overview\n\n`
    md += `| Attribute | Value |\n|-----------|-------|\n`
    md += `| Lagna | ${lagna || 'N/A'} |\n`
    md += `| Moon Sign | ${moon_sign || 'N/A'} |\n`
    md += `| Sun Sign | ${sun_sign || 'N/A'} |\n`
    md += `| Nakshatra | ${nakshatra || 'N/A'} |\n\n`
    md += `---\n\n`

    chapters.forEach(ch => {
      // Use correct field names from backend: chapter (not number), narrative (not content)
      const chapterNum = ch.chapter || ch.chapter_number || ch.number || '?'
      const chapterContent = ch.narrative || ch.content || ''
      const confidence = ch.confidence ? Math.round(ch.confidence * 100) : null
      const nature = ch.nature || 'mixed'

      md += `## ${chapterNum}. ${ch.title}\n\n`

      // Show confidence and nature indicator
      if (confidence !== null) {
        const natureEmoji = nature === 'benefic' ? '🟢' : nature === 'malefic' ? '🔴' : '🟡'
        md += `**Confidence:** ${confidence}% | **Nature:** ${natureEmoji} ${nature}\n\n`
      }

      md += `${chapterContent}\n\n`

      if (ch.key_points && ch.key_points.length > 0) {
        md += `**Key Points:**\n`
        ch.key_points.forEach(kp => {
          md += `- ${kp}\n`
        })
        md += `\n`
      }
      if (ch.rules_count && ch.rules_count > 0) {
        md += `*Based on ${ch.rules_count} classical rules*\n\n`
      }
      md += `---\n\n`
    })

    if (summary) {
      md += `## Summary\n\n${summary}\n\n`
    }

    md += `\n---\n*Generated by JyotishAI • Based on 1,389 validated classical rules*\n`

    const blob = new Blob([md], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `horoscope-${lagna || 'chart'}-${new Date().toISOString().split('T')[0]}.md`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  if (!hasChart || !chartDigest) {
    return (
      <div className="min-h-screen bg-surface pt-20 pb-24 px-4 flex flex-col items-center justify-center text-center">
        <Star className="text-on-surface-variant mb-4" size={48} />
        <p className="text-on-surface-variant mb-4 font-body">Your chart hasn't been computed yet.</p>
        <button
          onClick={() => navigate('/birth')}
          className="px-6 py-3 btn-primary"
        >
          Enter birth details
        </button>
      </div>
    )
  }

  const { lagna, lagna_degree, planets = {}, active_dasha, yogas = [], nakshatra, nakshatra_pada, lagna_nakshatra } = chartDigest
  const moon = planets['Moon'] || {}

  const handlePlanetClick = (planetName) => {
    setSelectedPlanet(selectedPlanet === planetName ? null : planetName)
  }

  return (
    <div className="min-h-screen bg-surface pt-14 pb-24 px-4 max-w-lg mx-auto">
      {/* Header + Edit/Recompute */}
      <div className="pt-4 pb-2 flex items-start justify-between">
        <div>
          <h1 className="text-lg font-headline font-semibold text-on-surface">
            {birthData?.name && birthData.name !== 'Native' ? `${birthData.name}'s Natal Chart` : 'Your Natal Chart'}
          </h1>
          <p className="text-xs text-on-surface-variant font-label">
            {lagna} Lagna · {nakshatra} {nakshatra_pada ? `Pada ${nakshatra_pada}` : ''} · Tap any planet
          </p>
          {birthData && (
            <p className="text-[10px] text-on-surface-variant/60 font-label mt-0.5">
              {birthData.dob} · {birthData.tob_original || birthData.tob} · {typeof birthData.pob === 'string' ? birthData.pob : birthData.pob?.name || ''}
            </p>
          )}
        </div>
        <div className="flex gap-1.5 mt-1">
          <button
            onClick={() => navigate('/birth')}
            title="Edit birth details"
            className="p-2 rounded-lg bg-surface-container hover:bg-surface-container-high transition-colors"
          >
            <Pencil size={14} className="text-on-surface-variant" />
          </button>
          <button
            onClick={async () => {
              if (!birthData) return
              try {
                const { computeChart } = await import('../lib/api')
                const pob = birthData.pob
                const result = await computeChart({
                  name: birthData.name,
                  gender: birthData.gender,
                  dob: birthData.dob,
                  tob: birthData.tob,
                  pob,
                  ayanamsha: birthData.ayanamsha || 'Lahiri',
                  source_reliability: birthData.source_reliability || 'birth_certificate',
                  session_id: useStore.getState().sessionId,
                })
                // setChart clears all derived state (research, report, btr)
                useStore.getState().setChart(result.chart_digest || result.chart, result.svg)
              } catch (e) { console.error('Recompute failed:', e) }
            }}
            title="Recompute chart with Swiss Ephemeris"
            className="p-2 rounded-lg bg-surface-container hover:bg-surface-container-high transition-colors"
          >
            <RefreshCw size={14} className="text-on-surface-variant" />
          </button>
        </div>
      </div>

      {/* Chart Type Tabs + Language Selector */}
      <div className="flex gap-1 mb-2 bg-surface-container rounded-xl p-1">
        {[
          { key: 'D1', label: 'Rasi (D1)' },
          { key: 'D9', label: 'Navamsa (D9)' },
          { key: 'D10', label: 'Dashamsa (D10)' },
        ].map(tab => (
          <button
            key={tab.key}
            onClick={() => setChartType(tab.key)}
            className={`flex-1 py-1.5 px-2 rounded-lg text-xs font-label font-medium transition-all ${
              chartType === tab.key
                ? 'bg-primary text-on-primary shadow-sm'
                : 'text-on-surface-variant hover:bg-surface-container-high'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Language selector */}
      <div className="flex justify-end mb-1">
        <select
          value={lang}
          onChange={e => { setLang(e.target.value); setLangState(e.target.value) }}
          className="text-[10px] px-2 py-0.5 bg-surface-container border border-outline-variant/30 rounded-lg text-on-surface-variant font-label"
        >
          {LANGUAGES.map(l => <option key={l.code} value={l.code}>{l.native}</option>)}
        </select>
      </div>

      {/* Chart Visualization with Vedic theme */}
      <div className="glass-panel p-4 mb-4 relative">
        <GaneshaWatermark opacity={0.04} />
        <ChartVisualization
          chartDigest={chartDigest}
          onPlanetClick={handlePlanetClick}
          chartType={chartType}
          lang={lang}
        />
      </div>

      {/* Birth Time Rectification — opt-in gate */}
      {/* Rectified badge — clear before/after display */}
      {isRectified && btrResult && (
        <div className={`mb-4 rounded-xl border overflow-hidden ${
          btrResult.shift_minutes === 0
            ? 'bg-tertiary-container/20 border-tertiary/30'
            : 'bg-primary-container/15 border-primary/30'
        }`}>
          <div className="p-3">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                <CheckCircle size={14} className={btrResult.shift_minutes === 0 ? 'text-tertiary' : 'text-primary'} />
                <span className={`text-xs font-label font-bold ${btrResult.shift_minutes === 0 ? 'text-tertiary' : 'text-primary'}`}>
                  {btrResult.shift_minutes === 0 ? 'Birth Time Verified' : 'Birth Time Rectified'}
                </span>
                <span className="text-[9px] bg-surface-container px-1.5 py-0.5 rounded-full text-on-surface-variant font-label">
                  {Math.round(btrResult.confidence * 100)}%
                </span>
              </div>
            </div>

            {btrResult.shift_minutes !== 0 && (
              <div className="grid grid-cols-3 gap-2 text-center">
                <div className="bg-surface/50 rounded-lg p-2">
                  <p className="text-[9px] text-on-surface-variant font-label">Original</p>
                  <p className="text-sm text-on-surface-variant font-mono line-through">{birthData?.tob_original || btrResult.stated_time}</p>
                </div>
                <div className="flex items-center justify-center">
                  <span className="text-primary text-xs font-bold">
                    {btrResult.shift_minutes > 0 ? '+' : ''}{btrResult.shift_minutes} min
                  </span>
                </div>
                <div className="bg-primary-container/30 rounded-lg p-2">
                  <p className="text-[9px] text-primary font-label font-bold">Rectified</p>
                  <p className="text-sm text-primary font-mono font-bold">{btrResult.rectified_time}</p>
                </div>
              </div>
            )}

            {btrResult.shift_minutes !== 0 && (
              <p className="text-[9px] text-on-surface-variant mt-2 font-body text-center">
                Chart, D9 Navamsa, and D10 Dashamsa have been recomputed with Swiss Ephemeris using the rectified time.
                All predictions now use the corrected chart.
              </p>
            )}
          </div>
        </div>
      )}

      {/* Unified: Profiling IS the verification. No separate BTR gate needed.
          ResearchValidation handles both profile building AND BTR triggering. */}

      {showBTR && !btrDone && !isRectified && (
        <div className="mb-4">
          <BTRChatInterface
            onComplete={async (result) => {
              setBtrDone(true)
              setShowBTR(false)
              setBTRResult(result)
              if (result.rectified_time && result.shift_minutes !== 0) {
                applyRectification(result.rectified_time, result.recomputed_chart || null)
                const newChart = result.recomputed_chart || chartDigest
                if (newChart) {
                  try {
                    const { analyzeResearch } = await import('../lib/api')
                    const newFindings = await analyzeResearch({
                      chart_data: newChart,
                      dob: birthData?.dob || '',
                      gender: birthData?.gender,
                    })
                    setResearchFindings(newFindings)
                  } catch { /* will use stale findings */ }
                }
              }
            }}
            onSkip={() => { setShowBTR(false); setBtrDone(true) }}
          />
        </div>
      )}

      {/* Research Validation — unified profiling + BTR trigger */}
      {researchFindings && !showBTR && (
        <ResearchValidation
          researchFindings={researchFindings}
          compact={true}
          onBTRTrigger={() => setShowBTR(true)}
        />
      )}

      {/* Selected Planet Info */}
      <AnimatePresence>
        {selectedPlanet && planets[selectedPlanet] && (
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -16 }}
            className="bg-surface-container-low rounded-xl p-4 mb-4 shadow-card"
          >
            <div className="flex items-center gap-3 mb-2">
              <div
                className="w-10 h-10 rounded-full flex items-center justify-center text-white font-bold text-sm"
                style={{ backgroundColor: PLANET_COLORS[selectedPlanet] || '#64748b' }}
              >
                {selectedPlanet.slice(0, 2)}
              </div>
              <div>
                <div className="font-headline font-semibold text-on-surface">{selectedPlanet}</div>
                <div className="text-xs text-on-surface-variant font-label">
                  {planets[selectedPlanet]?.sign} · {planets[selectedPlanet]?.degree?.toFixed(1)}°
                </div>
              </div>
            </div>
            <p className="text-on-surface-variant text-sm font-body">
              {PLANET_MEANINGS[selectedPlanet]}
            </p>
            {planets[selectedPlanet]?.nakshatra && (
              <p className="text-xs text-primary mt-2 font-label">
                Nakshatra: {planets[selectedPlanet].nakshatra} Pada {planets[selectedPlanet].pada}
              </p>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Current Dasha Period */}
      {active_dasha && (
        <div className="bg-surface-container-low rounded-xl p-4 mb-4 shadow-card">
          <h3 className="text-sm font-label font-semibold text-on-surface mb-3 flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-secondary-container animate-pulse" />
            Current Dasha Period
          </h3>

          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-primary text-xs font-label font-medium">Mahadasha</span>
                <p className="text-on-surface font-body font-semibold">{active_dasha.maha_dasha}</p>
              </div>
              <span className="text-on-surface-variant text-xs font-label">
                {active_dasha.start?.replace('-', '/')} – {active_dasha.end?.replace('-', '/')}
              </span>
            </div>

            {active_dasha.antar_dasha && (
              <div className="flex items-center justify-between pt-2 border-t border-outline-variant/20">
                <div>
                  <span className="text-secondary text-xs font-label font-medium">Antardasha</span>
                  <p className="text-on-surface font-body font-semibold">{active_dasha.antar_dasha}</p>
                </div>
                <span className="text-on-surface-variant text-xs font-label">
                  {active_dasha.antar_start?.replace('-', '/')} – {active_dasha.antar_end?.replace('-', '/')}
                </span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Moon & Lagna Details */}
      <div className="bg-surface-container-low rounded-xl p-4 mb-4 shadow-card">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <span className="text-on-surface-variant text-xs font-label">Moon Nakshatra</span>
            <p className="text-on-surface font-body font-medium">
              {moon.nakshatra} {moon.pada ? `Pada ${moon.pada}` : ''}
            </p>
            <p className="text-xs text-on-surface-variant font-label">
              {moon.sign} {moon.degree?.toFixed(1)}°
            </p>
          </div>
          <div>
            <span className="text-on-surface-variant text-xs font-label">Lagna</span>
            <p className="text-on-surface font-body font-medium">{lagna}</p>
            <p className="text-xs text-on-surface-variant font-label">
              {lagna_degree?.toFixed(1)}° · {lagna_nakshatra}
            </p>
          </div>
        </div>
      </div>

      {/* Yogas */}
      {yogas.length > 0 && (
        <div className="bg-surface-container-low rounded-xl p-4 mb-4 shadow-card">
          <h3 className="text-sm font-label font-semibold text-on-surface mb-3 flex items-center gap-2">
            <Star size={14} className="text-secondary" />
            Active Yogas
          </h3>
          <div className="flex flex-wrap gap-2">
            {yogas.map((yoga, i) => (
              <span
                key={i}
                className={`px-3 py-1.5 rounded-full text-sm font-body ${
                  yoga.strength === 'strong'
                    ? 'bg-tertiary-container/30 text-tertiary border border-tertiary/30'
                    : 'bg-secondary-container/30 text-secondary border border-secondary/30'
                }`}
              >
                {yoga.name}
                <span className="text-xs ml-1 opacity-70">({yoga.strength})</span>
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Trust Score Summary */}
      <div className="bg-surface-container-low rounded-xl p-4 mb-4 shadow-card">
        <div className="flex items-center justify-between mb-2">
          <span className="text-on-surface-variant text-sm font-label">Chart Accuracy</span>
          <span className="text-on-surface font-headline font-bold">{Math.round(trustScore)}%</span>
        </div>
        <div className="h-2 bg-surface-container-high rounded-full overflow-hidden mb-2">
          <div
            className="h-full bg-secondary-container transition-all duration-500"
            style={{ width: `${trustScore}%` }}
          />
        </div>
        <p className="text-xs text-on-surface-variant font-body">
          {trustScore < 30
            ? 'Verify your chart to improve prediction accuracy'
            : trustScore < 65
            ? 'Good progress! Continue verification for better predictions'
            : 'Chart well-calibrated for accurate predictions'}
        </p>
      </div>

      {/* Reports CTA — all report generation is on /reports screen */}
      <div className="bg-surface-container-low rounded-xl p-4 mb-4 shadow-card">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-label font-semibold text-on-surface flex items-center gap-2">
            <BookOpen size={14} className="text-primary" />
            Predictions & Reports
          </h3>
          <button
            onClick={() => navigate('/reports')}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-primary text-on-primary rounded-lg text-xs font-label font-medium hover:opacity-90 transition-all"
          >
            <FileText size={12} />
            View Reports
          </button>
        </div>
        <p className="text-on-surface-variant text-xs font-body mt-2">
          20-year life prediction · 5-domain analysis · Dasha table · Export data
        </p>
      </div>

      {/* Save with Email — simple identity */}
      <SaveWithEmail sessionId={useStore.getState().sessionId} name={birthData?.name || ''} />

      <div className="bg-surface-container-low rounded-xl p-4 mb-4 shadow-card">
        {/* Report content removed — all reporting is now on /reports screen */}
        {false && (
          <div>
            {report.format === 'enhanced' && !report.report_type && (
              <div className="mb-3 px-2 py-1 bg-tertiary-container/30 rounded text-[10px] text-tertiary font-label text-center">
                Enhanced Report with ML + Nadi + 6-Layer Timing
              </div>
            )}

            {/* Intelligent Report: Life Context Section */}
            {report.life_context && (
              <div className="mb-4 p-3 bg-primary-container/20 rounded-lg border border-primary/30">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-primary font-semibold text-sm">Your Life Context</span>
                  <span className="px-2 py-0.5 bg-primary text-on-primary text-[10px] rounded-full font-label">
                    Age {report.life_context.current_age}
                  </span>
                  {report.life_context.gender !== 'unknown' && (
                    <span className="px-2 py-0.5 bg-secondary-container text-on-secondary-container text-[10px] rounded-full font-label">
                      {report.life_context.gender}
                    </span>
                  )}
                </div>
                <p className="text-xs text-on-surface-variant font-body leading-relaxed mb-2">
                  {report.life_context.summary}
                </p>
                <div className="flex flex-wrap gap-1">
                  <span className="text-[10px] text-primary font-label">Focus areas:</span>
                  {(report.life_context.primary_concerns || []).slice(0, 4).map((concern, i) => (
                    <span key={i} className="px-1.5 py-0.5 bg-primary/10 text-primary text-[9px] rounded font-label">
                      {concern.replace(/_/g, ' ')}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Intelligent Report: Current Dasha Section */}
            {report.dasha_analysis && (
              <div className="mb-4 p-3 bg-tertiary-container/20 rounded-lg border border-tertiary/30">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-tertiary font-semibold text-sm">Current Dasha Period</span>
                  <span className="px-2 py-0.5 bg-tertiary text-on-tertiary text-[10px] rounded-full font-bold">
                    {report.dasha_analysis.full_period}
                  </span>
                </div>
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="p-2 bg-tertiary/10 rounded">
                    <span className="text-[9px] text-tertiary font-label block">Mahadasha</span>
                    <span className="text-xs font-bold text-on-surface">{report.dasha_analysis.mahadasha?.lord}</span>
                    <span className="text-[9px] text-on-surface-variant block">
                      {report.dasha_analysis.mahadasha?.years_remaining?.toFixed(1)}y left
                    </span>
                  </div>
                  <div className="p-2 bg-tertiary/10 rounded">
                    <span className="text-[9px] text-tertiary font-label block">Antardasha</span>
                    <span className="text-xs font-bold text-on-surface">{report.dasha_analysis.antardasha?.lord}</span>
                    <span className="text-[9px] text-on-surface-variant block">
                      {report.dasha_analysis.antardasha?.months_remaining}m left
                    </span>
                  </div>
                  <div className="p-2 bg-tertiary/10 rounded">
                    <span className="text-[9px] text-tertiary font-label block">Pratyantara</span>
                    <span className="text-xs font-bold text-on-surface">{report.dasha_analysis.pratyantardasha?.lord}</span>
                    <span className="text-[9px] text-on-surface-variant block">
                      {report.dasha_analysis.pratyantardasha?.days_remaining}d left
                    </span>
                  </div>
                </div>
              </div>
            )}

            {/* Intelligent Report: Event Timing Analysis */}
            {report.event_timing && Object.keys(report.event_timing).length > 0 && (
              <div className="mb-4 p-3 bg-secondary-container/20 rounded-lg border border-secondary/30">
                <span className="text-secondary font-semibold text-sm block mb-2">Life Event Timing</span>
                <div className="space-y-2">
                  {Object.entries(report.event_timing).map(([event, analysis]) => (
                    <div key={event} className="p-2 bg-secondary/5 rounded border border-secondary/10">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-xs font-medium text-on-surface capitalize">{event}</span>
                        <span className={`px-1.5 py-0.5 text-[9px] rounded font-label ${
                          analysis.prediction === 'on_time' ? 'bg-green-500/20 text-green-700' :
                          analysis.prediction === 'delayed' ? 'bg-amber-500/20 text-amber-700' :
                          analysis.prediction === 'possible_with_effort' ? 'bg-blue-500/20 text-blue-700' :
                          'bg-gray-500/20 text-gray-700'
                        }`}>
                          {analysis.prediction?.replace(/_/g, ' ')}
                        </span>
                      </div>
                      {analysis.reasoning && analysis.reasoning[0] && (
                        <p className="text-[10px] text-on-surface-variant leading-relaxed">
                          {analysis.reasoning[0]}
                        </p>
                      )}
                      {analysis.best_sub_period && (
                        <p className="text-[10px] text-secondary mt-1">
                          Best period: <span className="font-semibold">{analysis.best_sub_period}</span>
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Report Meta */}
            <div className="grid grid-cols-2 gap-3 mb-4 p-3 bg-surface-container rounded-lg">
              <div>
                <span className="text-[10px] text-on-surface-variant font-label">Lagna</span>
                <p className="text-sm text-on-surface font-medium">{report.lagna || 'N/A'}</p>
              </div>
              <div>
                <span className="text-[10px] text-on-surface-variant font-label">Moon Sign</span>
                <p className="text-sm text-on-surface font-medium">{report.moon_sign || 'N/A'}</p>
              </div>
              <div>
                <span className="text-[10px] text-on-surface-variant font-label">Sun Sign</span>
                <p className="text-sm text-on-surface font-medium">{report.sun_sign || 'N/A'}</p>
              </div>
              <div>
                <span className="text-[10px] text-on-surface-variant font-label">Nakshatra</span>
                <p className="text-sm text-on-surface font-medium">{report.nakshatra || 'N/A'}</p>
              </div>
            </div>

            {/* Executive Summary — The Clear Verdict */}
            {report.executive_summary && (
              <div className="mb-4 p-4 bg-gradient-to-r from-primary/10 to-tertiary/10 rounded-lg border border-primary/30">
                <span className="text-primary font-bold text-sm block mb-2">Executive Summary</span>
                <p className="text-sm text-on-surface leading-relaxed font-body">
                  {report.executive_summary}
                </p>
              </div>
            )}

            {/* Life Theme — Career Archetype & Dominant Planets */}
            {report.life_theme && (
              <div className="mb-4 p-3 bg-amber-50 rounded-lg border border-amber-300">
                <span className="text-amber-800 font-semibold text-sm block mb-2">Life Theme & Career Direction</span>
                <p className="text-sm text-amber-900 mb-2">{report.life_theme.theme_summary}</p>
                <div className="flex flex-wrap gap-2">
                  {(report.life_theme.dominant_planets || []).map((p, i) => (
                    <span key={i} className="px-2 py-1 bg-amber-100 text-amber-800 text-[10px] rounded-full font-medium">
                      #{i+1} {p.planet} ({p.power}/100) — {p.nature}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Life State Inference — Dasha-aware nuanced state */}
            {report.life_state_inference && (
              <div className="mb-4 p-3 bg-cyan-50 rounded-lg border border-cyan-200">
                <span className="text-cyan-800 font-semibold text-sm block mb-1">Your Current Life State</span>
                <p className="text-sm text-cyan-900 leading-relaxed">{report.life_state_inference.nuanced_state}</p>
                {report.life_state_inference.emotional_tone && (
                  <p className="text-xs text-cyan-700 mt-1 italic">Emotional tone: {report.life_state_inference.emotional_tone}</p>
                )}
              </div>
            )}

            {/* Event Probabilities */}
            {report.event_probabilities && Object.keys(report.event_probabilities).length > 0 && (
              <div className="mb-4 p-3 bg-sky-50 rounded-lg border border-sky-200">
                <span className="text-sky-800 font-semibold text-sm block mb-2">Life Event Probability</span>
                <div className="space-y-2">
                  {Object.entries(report.event_probabilities).map(([topic, events]) => (
                    <div key={topic}>
                      <span className="text-xs font-medium text-sky-900 capitalize">{topic.replace(/_/g, ' ')}:</span>
                      <div className="flex flex-wrap gap-1 mt-1">
                        {events.slice(0, 3).map((ev, i) => (
                          <span key={i} className={`px-2 py-0.5 rounded text-[10px] ${
                            ev.probability >= 0.7 ? 'bg-green-100 text-green-800' :
                            ev.probability >= 0.5 ? 'bg-yellow-100 text-yellow-800' :
                            'bg-gray-100 text-gray-600'
                          }`}>
                            {ev.event} ({Math.round(ev.probability * 100)}%)
                          </span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Personality Profile */}
            {report.personality_profile && (
              <div className="mb-4 p-3 bg-indigo-50 rounded-lg border border-indigo-200">
                <span className="text-indigo-800 font-semibold text-sm block mb-2">Personality Profile</span>
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div><span className="text-indigo-600 font-medium">Style:</span> {report.personality_profile.personality_style}</div>
                  <div><span className="text-indigo-600 font-medium">Decisions:</span> {report.personality_profile.decision_making}</div>
                  <div><span className="text-indigo-600 font-medium">Risk:</span> {report.personality_profile.risk_tolerance}</div>
                  <div><span className="text-indigo-600 font-medium">Lagna:</span> {report.personality_profile.lagna_nature}</div>
                </div>
              </div>
            )}

            {/* Dasha Timeline with Calendar Dates */}
            {report.dasha_timeline && report.dasha_timeline.length > 0 && (
              <div className="mb-4 p-3 bg-violet-50 rounded-lg border border-violet-200">
                <span className="text-violet-800 font-semibold text-sm block mb-2">Dasha Timeline (Calendar Dates)</span>
                <div className="space-y-2">
                  {report.dasha_timeline.map((period, i) => (
                    <div key={i} className="flex items-center justify-between p-2 bg-violet-100/50 rounded text-xs">
                      <div>
                        <span className="font-semibold text-violet-900">{period.level}: {period.lord}</span>
                        {period.is_yogakaraka && <span className="ml-1 px-1 bg-violet-600 text-white text-[8px] rounded">YOGAKARAKA</span>}
                      </div>
                      <span className="text-violet-700">{period.start?.slice(0,7)} → {period.end?.slice(0,7)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Saturn Transit Warning (Sade-Sati) */}
            {report.saturn_transit_warning && (
              <div className="mb-4 p-3 bg-red-50 rounded-lg border border-red-300">
                <span className="text-red-800 font-bold text-sm block mb-1">Saturn Transit Alert</span>
                {report.saturn_transit_warning.sade_sati?.is_active && (
                  <p className="text-xs text-red-700">
                    <strong>Sade-Sati Active ({report.saturn_transit_warning.sade_sati.phase} phase)</strong> — {report.saturn_transit_warning.sade_sati.description}
                  </p>
                )}
              </div>
            )}

            {/* Dasha Transition Alerts */}
            {report.dasha_transition_alerts && report.dasha_transition_alerts.length > 0 && (
              <div className="mb-4 p-3 bg-orange-50 rounded-lg border border-orange-300">
                <span className="text-orange-800 font-semibold text-sm block mb-1">Upcoming Transitions</span>
                {report.dasha_transition_alerts.map((alert, i) => (
                  <p key={i} className="text-xs text-orange-700">{alert}</p>
                ))}
              </div>
            )}

            {/* Graded Yogas */}
            {report.graded_yogas && report.graded_yogas.length > 0 && (
              <div className="mb-4 p-3 bg-purple-50 rounded-lg border border-purple-200">
                <span className="text-purple-800 font-semibold text-sm block mb-2">Active Yogas (Graded)</span>
                <div className="flex flex-wrap gap-2">
                  {report.graded_yogas.map((y, i) => (
                    <span key={i} className={`px-2 py-1 rounded-full text-[10px] font-semibold ${
                      y.grade === 'POTENT' ? 'bg-purple-600 text-white' :
                      y.grade === 'ACTIVE' ? 'bg-purple-200 text-purple-800' :
                      'bg-gray-200 text-gray-600'
                    }`}>
                      {y.name} — {y.grade} ({y.avg_planet_power}/100)
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Risk Assessment */}
            {report.risk_assessment && report.risk_assessment.length > 0 && (
              <div className="mb-4 p-3 bg-red-50/50 rounded-lg border border-red-200">
                <span className="text-red-800 font-semibold text-sm block mb-2">Risk Assessment</span>
                <div className="space-y-1">
                  {report.risk_assessment.map((risk, i) => (
                    <div key={i} className="flex items-center gap-2 text-xs">
                      <span className={`px-1.5 py-0.5 rounded text-[9px] font-bold ${
                        risk.severity === 'HIGH' ? 'bg-red-200 text-red-800' : 'bg-yellow-200 text-yellow-800'
                      }`}>{risk.severity}</span>
                      <span className="text-on-surface-variant">{risk.planet ? `${risk.planet}: ` : ''}{risk.detail}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Action Plan */}
            {report.action_plan && report.action_plan.length > 0 && (
              <div className="mb-4 p-3 bg-emerald-50 rounded-lg border border-emerald-300">
                <span className="text-emerald-800 font-bold text-sm block mb-2">12-Month Action Plan</span>
                <div className="space-y-2">
                  {report.action_plan.map((action, i) => (
                    <div key={i} className="p-2 bg-emerald-100/50 rounded border-l-3 border-emerald-500">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-xs font-semibold text-emerald-900">{action.period}</span>
                        <span className={`px-1 py-0.5 rounded text-[8px] ${
                          action.risk_level === 'low' ? 'bg-green-200 text-green-800' :
                          action.risk_level === 'high' ? 'bg-red-200 text-red-800' :
                          'bg-yellow-200 text-yellow-800'
                        }`}>{action.risk_level} risk</span>
                      </div>
                      <p className="text-[11px] text-emerald-800">{action.focus}</p>
                      <p className="text-[9px] text-emerald-600 mt-1">Dasha: {action.dasha}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Specific Remedies */}
            {report.specific_remedies && report.specific_remedies.length > 0 && (
              <div className="mb-4 p-3 bg-teal-50 rounded-lg border border-teal-200">
                <span className="text-teal-800 font-semibold text-sm block mb-2">Recommended Remedies</span>
                <div className="space-y-3">
                  {report.specific_remedies.map((rem, i) => (
                    <div key={i} className="p-2 bg-teal-100/50 rounded">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-semibold text-xs text-teal-900">{rem.planet}</span>
                        <span className="text-[9px] text-teal-600">(power {rem.power}/100)</span>
                        <span className={`px-1 py-0.5 rounded text-[8px] font-bold ${
                          rem.urgency?.includes('HIGH') ? 'bg-red-200 text-red-800' : 'bg-yellow-200 text-yellow-800'
                        }`}>{rem.urgency?.split('(')[0]}</span>
                      </div>
                      {rem.safety && (
                        <p className={`text-[9px] mb-1 font-medium ${
                          rem.safety.includes('SAFE') ? 'text-green-700' :
                          rem.safety.includes('BEHAVIORAL') ? 'text-orange-700' : 'text-red-700'
                        }`}>{rem.safety}</p>
                      )}
                      <div className="grid grid-cols-2 gap-1 text-[10px] text-teal-800">
                        <div>Gemstone: {rem.gemstone}</div>
                        <div>Mantra: {rem.mantra}</div>
                        <div>Fasting: {rem.fasting}</div>
                        <div>Charity: {rem.charity}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Chapters - Use intelligent chapters if available */}
            <div className="space-y-2 mb-4">
              {((report.intelligent_chapters?.length > 0 ? report.intelligent_chapters : report.chapters) || []).map((ch, idx) => (
                <div key={idx} className="border border-outline-variant/30 rounded-lg overflow-hidden">
                  <button
                    onClick={() => setExpandedChapter(expandedChapter === idx ? null : idx)}
                    className="w-full flex items-center justify-between p-3 hover:bg-surface-container/50 transition-colors"
                  >
                    <div className="flex items-center gap-2">
                      <span className="w-6 h-6 rounded-full bg-primary-container text-on-primary-container text-xs font-bold flex items-center justify-center">
                        {ch.chapter || ch.chapter_number || ch.number || idx + 1}
                      </span>
                      <span className="text-sm text-on-surface font-medium">{ch.title}</span>
                      {ch.life_context_importance && ch.life_context_importance >= 0.9 && (
                        <span className="px-1 py-0.5 bg-primary/20 text-primary text-[8px] rounded font-label">
                          PRIORITY
                        </span>
                      )}
                    </div>
                    <div className="flex items-center gap-2">
                      {(() => {
                        // Handle both enhanced (object) and standard (number) confidence formats
                        const conf = typeof ch.confidence === 'object'
                          ? (ch.confidence.overall || 50) / 100
                          : (ch.confidence || 0.5)
                        const confPct = conf > 1 ? conf : conf * 100
                        return (
                          <span className={`px-2 py-0.5 rounded-full text-[10px] font-label ${
                            confPct >= 70 ? 'bg-tertiary-container text-on-tertiary-container' :
                            confPct >= 50 ? 'bg-secondary-container text-on-secondary-container' :
                            'bg-surface-container-high text-on-surface-variant'
                          }`}>
                            {Math.round(confPct)}%
                          </span>
                        )
                      })()}
                      {expandedChapter === idx ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                    </div>
                  </button>

                  <AnimatePresence>
                    {expandedChapter === idx && (
                      <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: 'auto', opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        className="overflow-hidden"
                      >
                        <div className="px-3 pb-3 border-t border-outline-variant/20">
                          {/* Check if intelligent chapter with Past/Present/Future */}
                          {/* Support both ch.past and ch.sections.past formats */}
                          {(ch.past || ch.present || ch.future || ch.sections?.past || ch.sections?.present || ch.sections?.future) ? (
                            <>
                              {/* Dasha Context Header */}
                              {ch.dasha_context && (
                                <div className="pt-3 mb-3 p-2 bg-amber-50 border-l-3 border-amber-500 rounded">
                                  <span className="text-[10px] text-amber-700 font-label font-semibold uppercase">Current Period</span>
                                  <p className="text-xs text-amber-900 font-body mt-1">
                                    {typeof ch.dasha_context === 'string' ? ch.dasha_context : ch.dasha_context.display || 'Unknown period'}
                                  </p>
                                </div>
                              )}

                              {/* PAST Section - Pink */}
                              {(ch.past || ch.sections?.past) && (
                                <div className="pt-3 mb-3 p-3 bg-pink-50 border-l-4 border-pink-500 rounded">
                                  <span className="text-[10px] text-pink-700 font-label font-semibold uppercase">{(ch.past || ch.sections?.past)?.title || 'What Happened (Past)'}</span>
                                  <div className="mt-1 prose prose-sm max-w-none text-pink-900">
                                    <ReactMarkdown components={MarkdownComponents}>
                                      {(ch.past || ch.sections?.past)?.content || 'No past analysis available.'}
                                    </ReactMarkdown>
                                  </div>
                                </div>
                              )}

                              {/* PRESENT Section - Green */}
                              {(ch.present || ch.sections?.present) && (
                                <div className="mb-3 p-3 bg-green-50 border-l-4 border-green-500 rounded">
                                  <span className="text-[10px] text-green-700 font-label font-semibold uppercase">{(ch.present || ch.sections?.present)?.title || 'Current Situation (Present)'}</span>
                                  <div className="mt-1 prose prose-sm max-w-none text-green-900">
                                    <ReactMarkdown components={MarkdownComponents}>
                                      {(ch.present || ch.sections?.present)?.content || 'No present analysis available.'}
                                    </ReactMarkdown>
                                  </div>
                                </div>
                              )}

                              {/* FUTURE Section - Blue */}
                              {(ch.future || ch.sections?.future) && (
                                <div className="mb-3 p-3 bg-blue-50 border-l-4 border-blue-500 rounded">
                                  <span className="text-[10px] text-blue-700 font-label font-semibold uppercase">{(ch.future || ch.sections?.future)?.title || 'Timing Recommendation (Future)'}</span>
                                  <div className="mt-1 prose prose-sm max-w-none text-blue-900">
                                    <ReactMarkdown components={MarkdownComponents}>
                                      {(ch.future || ch.sections?.future)?.content || 'No future analysis available.'}
                                    </ReactMarkdown>
                                  </div>
                                </div>
                              )}

                              {/* Key Classical Rules */}
                              {ch.key_rules && ch.key_rules.length > 0 && (
                                <div className="mt-3 p-2 bg-purple-50 border border-purple-200 rounded">
                                  <span className="text-[10px] text-purple-700 font-label font-semibold uppercase">Key Classical Rules</span>
                                  <div className="mt-1 text-xs text-purple-900">
                                    {ch.key_rules.slice(0, 5).map((rule, ri) => (
                                      <p key={ri} className="mb-1">• {typeof rule === 'string' ? rule.slice(0, 120) : rule.text?.slice(0, 120)}...</p>
                                    ))}
                                  </div>
                                </div>
                              )}

                              {/* Rule Synthesis Summary */}
                              {ch.rule_synthesis && (
                                <div className="mt-2 p-2 bg-gray-50 border border-gray-200 rounded flex items-center gap-3">
                                  <span className="text-xs">
                                    ✅ {ch.rule_synthesis.positive_count || 0} favorable,
                                    {' '}{ch.rule_synthesis.challenging_count || 0} challenging indicators
                                  </span>
                                  <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                                    (ch.rule_synthesis.balance_score || 0.5) >= 0.6 ? 'bg-green-100 text-green-800' :
                                    (ch.rule_synthesis.balance_score || 0.5) >= 0.4 ? 'bg-yellow-100 text-yellow-800' :
                                    'bg-red-100 text-red-800'
                                  }`}>
                                    {Math.round((ch.rule_synthesis.balance_score || 0.5) * 100)}% Overall
                                  </span>
                                </div>
                              )}
                            </>
                          ) : (
                            /* Classical Analysis / Narrative - Rendered as Markdown */
                            <div className="pt-3">
                              <span className="text-[10px] text-primary font-label font-semibold uppercase">Analysis</span>
                              <div className="mt-1 prose prose-sm max-w-none">
                                <ReactMarkdown components={MarkdownComponents}>
                                  {ch.classical_analysis || ch.narrative || ch.content || 'Analysis not available'}
                                </ReactMarkdown>
                              </div>
                            </div>
                          )}

                          {/* Planetary Influence (enhanced format) */}
                          {ch.planetary_influence && (
                            <div className="mt-3 p-2 bg-primary-container/10 rounded-lg border border-primary/20">
                              <span className="text-[10px] text-primary font-label font-semibold uppercase">Planetary Influence</span>
                              <p className="text-xs text-on-surface-variant font-body mt-1">{ch.planetary_influence}</p>
                            </div>
                          )}

                          {/* ML Prediction (enhanced format) */}
                          {ch.ml_prediction && (
                            <div className="mt-3 p-2 bg-tertiary-container/20 rounded-lg border border-tertiary/20">
                              <div className="flex items-center justify-between">
                                <span className="text-[10px] text-tertiary font-label font-semibold uppercase">ML Prediction</span>
                                <span className="text-sm text-tertiary font-bold">{Math.round(ch.ml_prediction.score)}%</span>
                              </div>
                              {ch.ml_prediction.top_factors && (
                                <div className="mt-1 flex flex-wrap gap-1">
                                  {ch.ml_prediction.top_factors.slice(0, 3).map(([factor, pct], fi) => (
                                    <span key={fi} className="text-[9px] px-1.5 py-0.5 bg-tertiary/10 text-tertiary rounded">
                                      {factor.replace(/_/g, ' ')} ({Math.abs(pct)}%)
                                    </span>
                                  ))}
                                </div>
                              )}
                            </div>
                          )}

                          {/* Similar Charts (enhanced format) */}
                          {ch.similar_charts && (
                            <div className="mt-3 p-2 bg-secondary-container/20 rounded-lg border border-secondary/20">
                              <span className="text-[10px] text-secondary font-label font-semibold uppercase">Similar Charts</span>
                              <p className="text-xs text-on-surface-variant font-body mt-1">
                                Among {ch.similar_charts.total_charts} charts with {ch.similar_charts.matching_pattern}
                              </p>
                              {ch.similar_charts.outcome_stats && (
                                <p className="text-xs text-secondary font-medium mt-1">
                                  {Math.round((ch.similar_charts.outcome_stats.happy_outcome || 0.5) * 100)}% had positive outcomes
                                </p>
                              )}
                            </div>
                          )}

                          {/* Timing Analysis (enhanced format) */}
                          {ch.timing_analysis && (
                            <div className="mt-3 p-2 bg-surface-container rounded-lg border border-outline-variant/30">
                              <span className="text-[10px] text-on-surface-variant font-label font-semibold uppercase">Timing Window</span>
                              <p className="text-xs text-on-surface font-medium mt-1">
                                {ch.timing_analysis.window_start} → {ch.timing_analysis.window_end}
                              </p>
                              <p className="text-[10px] text-on-surface-variant mt-0.5">
                                ({ch.timing_analysis.layers_aligned}/6 timing layers aligned)
                              </p>
                              {ch.timing_analysis.layer_details && (
                                <div className="mt-1 space-y-0.5">
                                  {ch.timing_analysis.layer_details.slice(0, 3).map((detail, di) => (
                                    <p key={di} className="text-[9px] text-on-surface-variant/70">• {detail}</p>
                                  ))}
                                </div>
                              )}
                            </div>
                          )}

                          {/* Confidence Breakdown (enhanced format) */}
                          {ch.confidence && typeof ch.confidence === 'object' && (
                            <div className="mt-3 grid grid-cols-4 gap-1 text-center">
                              <div className="p-1 bg-surface-container rounded">
                                <span className="text-[8px] text-on-surface-variant block">Rules</span>
                                <span className="text-[10px] text-on-surface font-medium">{Math.round(ch.confidence.rules || 0)}%</span>
                              </div>
                              <div className="p-1 bg-surface-container rounded">
                                <span className="text-[8px] text-on-surface-variant block">ML</span>
                                <span className="text-[10px] text-on-surface font-medium">{Math.round(ch.confidence.ml || 0)}%</span>
                              </div>
                              <div className="p-1 bg-surface-container rounded">
                                <span className="text-[8px] text-on-surface-variant block">Nadi</span>
                                <span className="text-[10px] text-on-surface font-medium">{Math.round(ch.confidence.nadi || 0)}%</span>
                              </div>
                              <div className="p-1 bg-surface-container rounded">
                                <span className="text-[8px] text-on-surface-variant block">Timing</span>
                                <span className="text-[10px] text-on-surface font-medium">{Math.round(ch.confidence.timing || 0)}%</span>
                              </div>
                            </div>
                          )}

                          {/* Key Points (standard format) */}
                          {ch.key_points && ch.key_points.length > 0 && (
                            <div className="mt-3 p-2 bg-secondary-container/20 rounded-lg">
                              <span className="text-[10px] text-secondary font-label font-medium">Key Points</span>
                              <ul className="mt-1 space-y-1">
                                {ch.key_points.map((kp, kpi) => (
                                  <li key={kpi} className="text-xs text-on-surface-variant font-body flex items-start gap-1.5">
                                    <span className="text-secondary">•</span>
                                    {kp}
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {/* Generic Comparison (enhanced format) */}
                          {ch.generic_comparison && (
                            <div className="mt-3 p-2 bg-error-container/10 rounded-lg border border-error/10">
                              <span className="text-[10px] text-on-surface-variant/70 font-label">vs Generic Astrology:</span>
                              <p className="text-[10px] text-on-surface-variant/60 italic mt-0.5">"{ch.generic_comparison}"</p>
                              <p className="text-[9px] text-error/50 mt-0.5">(No reasoning, no ML, no timing)</p>
                            </div>
                          )}

                          {/* Rules Applied */}
                          {ch.rules_applied && ch.rules_applied.length > 0 && !ch.generic_comparison && (
                            <p className="text-[10px] text-on-surface-variant/70 font-label mt-2 italic">
                              Rules: {ch.rules_applied.slice(0, 3).join(', ')}{ch.rules_applied.length > 3 ? '...' : ''}
                            </p>
                          )}
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              ))}
            </div>

            {/* Validation Questions — Help Us Improve Accuracy */}
            {report.feedback_hooks?.validation_questions?.length > 0 && (
              <div className="mb-4 p-3 bg-slate-50 rounded-lg border border-slate-300">
                <span className="text-slate-800 font-semibold text-sm block mb-2">Validate This Report</span>
                <p className="text-[10px] text-slate-500 mb-2">Help us improve accuracy — confirm if these predictions match your experience:</p>
                {report.feedback_hooks.validation_questions.map((vq, i) => (
                  <div key={i} className="p-2 bg-white rounded border border-slate-200 mb-2">
                    <p className="text-xs text-slate-700">{vq.question}</p>
                    <div className="flex gap-2 mt-2">
                      <button className="px-3 py-1 bg-green-100 text-green-800 text-[10px] rounded hover:bg-green-200 transition-colors">
                        Yes, accurate
                      </button>
                      <button className="px-3 py-1 bg-red-100 text-red-800 text-[10px] rounded hover:bg-red-200 transition-colors">
                        No, didn't happen
                      </button>
                      <button className="px-3 py-1 bg-gray-100 text-gray-600 text-[10px] rounded hover:bg-gray-200 transition-colors">
                        Partially
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Report Metadata */}
            {report.generation_metadata && (
              <div className="mb-4 text-[9px] text-on-surface-variant/50 flex flex-wrap gap-3">
                <span>Ayanamsa: {report.ayanamsa || 'Lahiri'}</span>
                <span>House: {report.house_system || 'Whole Sign'}</span>
                <span>Rules: {report.generation_metadata.total_rules_applied}</span>
                <span>Engine: {report.generation_metadata.reasoning_engine}</span>
              </div>
            )}

            {/* Export Buttons */}
            <div className="flex gap-2">
              <button
                onClick={exportToPDF}
                className="flex-1 flex items-center justify-center gap-1.5 px-3 py-2 bg-primary rounded-lg text-on-primary text-xs font-label font-medium hover:opacity-90 transition-all"
              >
                <Download size={12} />
                Export PDF
              </button>
              <button
                onClick={downloadMarkdown}
                className="flex-1 flex items-center justify-center gap-1.5 px-3 py-2 bg-secondary-container rounded-lg text-on-secondary-container text-xs font-label font-medium hover:opacity-90 transition-all"
              >
                <FileText size={12} />
                Download MD
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Action Buttons */}
      <div className="space-y-3">
        <button
          onClick={() => navigate('/nadi')}
          className="w-full py-4 btn-primary flex items-center justify-center gap-2"
        >
          <Fingerprint size={18} />
          Verify Your Chart
          <ArrowRight size={16} />
        </button>

        <button
          onClick={() => navigate('/forecast')}
          className="w-full py-3 btn-secondary flex items-center justify-center gap-2"
        >
          <TrendingUp size={18} />
          View 10-Year Forecast
        </button>
      </div>
    </div>
  )
}
