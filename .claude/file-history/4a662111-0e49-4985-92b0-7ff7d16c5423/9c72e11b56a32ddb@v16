import { useState, useEffect, useRef } from 'react'
import { useStore } from '../store'
import { generateLifeReport, exportChartData, getDashaTable, submitPredictionFeedback, translateReport } from '../lib/api'
import { LANGUAGES, getLang } from '../lib/translations'
import { Download, Loader2, FileText, Calendar, BarChart3, Star, Clock, ChevronDown, ChevronUp, CheckCircle, XCircle, MinusCircle } from 'lucide-react'
import VedicLoader from '../components/VedicLoader'
import ResearchValidation from '../components/ResearchValidation'
import { OmIcon } from '../components/VedicTheme'
import ReactMarkdown from 'react-markdown'

// Star rating colors matching Vedic design
const starColor = (count) => {
  if (count >= 5) return 'text-tertiary'      // Green — excellent
  if (count >= 4) return 'text-primary'        // Deep red — good
  if (count >= 3) return 'text-secondary'      // Amber — mixed
  if (count >= 2) return 'text-orange-700'     // Orange — challenging
  return 'text-error'                          // Red — difficult
}

const badgeStyle = (type) => {
  const styles = {
    'CURRENT': 'bg-tertiary-container text-on-tertiary',
    'PAST': 'bg-surface-container-high text-on-surface-variant',
    'FUTURE': 'bg-primary-container text-on-primary-container',
    'NEAR': 'bg-secondary-container text-on-secondary-container',
    'PEAK': 'bg-secondary-container text-on-secondary-container',
    'WARN': 'bg-error-container text-error',
  }
  return styles[type] || 'bg-surface-container text-on-surface-variant'
}

// Markdown components factory — takes chart context for feedback buttons
function createReportMarkdown(chartId, lagna, dob) {
return {
  h1: ({children}) => <h1 className="text-lg font-serif font-bold text-on-surface mb-3 pb-2 border-b border-outline-variant/30">{children}</h1>,
  h2: ({children}) => {
    const text = String(children)
    // Era banners — detect "Mahadasha" in h2
    if (text.includes('Mahadasha') && text.includes('·')) {
      const isVenus = text.toLowerCase().includes('venus')
      const isKetu = text.toLowerCase().includes('ketu')
      return (
        <div className={`mt-4 mb-3 p-3 rounded-xl border ${
          isVenus ? 'bg-tertiary-container/20 border-tertiary/40' :
          isKetu ? 'bg-surface-container-high border-outline-variant/40' :
          'bg-primary-container/10 border-primary/20'
        }`}>
          <h2 className={`text-sm font-serif font-semibold ${
            isVenus ? 'text-tertiary' : isKetu ? 'text-on-surface-variant' : 'text-primary'
          }`}>{children}</h2>
        </div>
      )
    }
    // Domain headers
    return <h2 className="text-base font-serif font-bold text-on-surface mt-5 mb-2 pb-1 border-b-2 border-primary/30">{children}</h2>
  },
  h3: ({children}) => <h3 className="text-sm font-serif font-semibold text-primary mt-3 mb-1">{children}</h3>,
  h4: ({children}) => <h4 className="text-xs font-semibold text-on-surface-variant mt-2 mb-1">{children}</h4>,
  p: ({children}) => {
    const text = String(children)
    // Highlight boxes — detect special patterns
    if (text.startsWith('⚠') || text.startsWith('⚡') || text.startsWith('💡')) {
      return <div className="my-2 p-2.5 bg-secondary-container/20 border-l-3 border-secondary rounded-r-lg text-xs text-on-surface-variant leading-relaxed">{children}</div>
    }
    return <p className="text-[13px] text-on-surface-variant leading-relaxed mb-2 font-body">{children}</p>
  },
  strong: ({children}) => {
    const text = String(children)
    // Period headers — detect "Planet–Planet · Date" pattern
    if (text.includes('·') && (text.includes('–') || text.includes('—'))) {
      // Extract temporal badge
      let badge = ''
      let badgeType = 'PAST'
      if (text.includes('[CURRENT]') || text.includes('CURRENT')) { badge = 'CURRENT'; badgeType = 'CURRENT' }
      else if (text.includes('[FUTURE]') || text.includes('FUTURE')) { badge = 'FUTURE'; badgeType = 'FUTURE' }
      else if (text.includes('[PAST]') || text.includes('PAST')) { badge = 'PAST'; badgeType = 'PAST' }
      else if (text.includes('[NEAR')) { badge = 'NEAR FUTURE'; badgeType = 'NEAR' }

      const isPast = badgeType === 'PAST' || badgeType === 'CURRENT'
      return (
        <div className={`mt-3 p-3 bg-surface-container-low rounded-xl border ${
          badgeType === 'CURRENT' ? 'border-tertiary border-2' :
          badgeType === 'FUTURE' ? 'border-primary/30' :
          'border-outline-variant/20'
        }`}>
          <div className="flex items-start justify-between gap-2">
            <span className="text-sm font-semibold text-on-surface font-serif flex-1">{children}</span>
            {badge && <span className={`px-2 py-0.5 rounded-full text-[10px] font-label font-medium ${badgeStyle(badgeType)}`}>{badge}</span>}
          </div>
          {isPast && <PeriodFeedback periodText={text} chartId={chartId} lagna={lagna} dob={dob} />}
        </div>
      )
    }
    // Star ratings
    if (text.includes('★')) {
      const starCount = (text.match(/★/g) || []).length
      return <span className={`font-semibold ${starColor(starCount)}`}>{children}</span>
    }
    return <strong className="font-semibold text-on-surface">{children}</strong>
  },
  ul: ({children}) => <ul className="list-disc list-inside text-[13px] text-on-surface-variant mb-2 space-y-0.5 ml-1">{children}</ul>,
  ol: ({children}) => <ol className="list-decimal list-inside text-[13px] text-on-surface-variant mb-2 space-y-0.5 ml-1">{children}</ol>,
  li: ({children}) => <li className="text-[13px] text-on-surface-variant leading-relaxed">{children}</li>,
  em: ({children}) => <em className="italic text-primary/80">{children}</em>,
  blockquote: ({children}) => <blockquote className="border-l-3 border-tertiary pl-3 italic text-on-surface-variant/80 my-2 text-[13px]">{children}</blockquote>,
  hr: () => <hr className="my-4 border-outline-variant/20" />,
  code: ({children}) => <code className="bg-surface-container px-1 py-0.5 rounded text-[11px] font-mono text-primary">{children}</code>,
}
}  // end createReportMarkdown

// Inline Feedback Component for period predictions
function PeriodFeedback({ periodText, chartId, lagna, dob }) {
  const [rating, setRating] = useState(null) // 'accurate' | 'partial' | 'wrong'
  const [note, setNote] = useState('')
  const [submitted, setSubmitted] = useState(false)
  const [showNote, setShowNote] = useState(false)

  const handleSubmit = async (accuracy) => {
    setRating(accuracy)
    setSubmitted(true)
    // Extract period info from text
    const mdMatch = periodText.match(/^([A-Za-z]+)[–—-]([A-Za-z]+)/)
    const md = mdMatch?.[1] || ''
    const ad = mdMatch?.[2] || ''
    try {
      await submitPredictionFeedback({
        chart_id: chartId || `${lagna}_${dob}`,
        dob, lagna,
        domain: '', // Will be inferred from context
        period_md: md,
        period_ad: ad,
        accuracy,
        user_note: note,
        prediction_text: periodText.slice(0, 300),
        dasha_combination: `${md}-${ad}`,
      })
    } catch (e) {
      console.error('Feedback submit failed:', e)
    }
  }

  if (submitted) {
    return (
      <div className="flex items-center gap-1.5 mt-1.5 mb-1">
        {rating === 'accurate' && <span className="text-[10px] px-2 py-0.5 bg-tertiary-container/30 text-tertiary rounded-full font-label flex items-center gap-1"><CheckCircle size={10}/>Confirmed</span>}
        {rating === 'partial' && <span className="text-[10px] px-2 py-0.5 bg-secondary-container/30 text-secondary rounded-full font-label flex items-center gap-1"><MinusCircle size={10}/>Partial</span>}
        {rating === 'wrong' && <span className="text-[10px] px-2 py-0.5 bg-error-container/30 text-error rounded-full font-label flex items-center gap-1"><XCircle size={10}/>Denied</span>}
        <span className="text-[9px] text-on-surface-variant/50">Feedback recorded</span>
      </div>
    )
  }

  return (
    <div className="mt-1.5 mb-1">
      <div className="flex items-center gap-1.5">
        <span className="text-[9px] text-on-surface-variant/50 font-label">Was this accurate?</span>
        <button onClick={() => handleSubmit('accurate')}
          className="px-2 py-0.5 text-[9px] bg-tertiary-container/20 text-tertiary rounded-full hover:bg-tertiary-container/40 transition-colors font-label">
          ✓ Yes
        </button>
        <button onClick={() => handleSubmit('partial')}
          className="px-2 py-0.5 text-[9px] bg-secondary-container/20 text-secondary rounded-full hover:bg-secondary-container/40 transition-colors font-label">
          ◐ Partially
        </button>
        <button onClick={() => { setShowNote(true) }}
          className="px-2 py-0.5 text-[9px] bg-error-container/20 text-error rounded-full hover:bg-error-container/40 transition-colors font-label">
          ✗ No
        </button>
      </div>
      {showNote && (
        <div className="flex gap-1 mt-1">
          <input type="text" placeholder="What actually happened?" value={note} onChange={e => setNote(e.target.value)}
            className="flex-1 text-[10px] px-2 py-1 bg-surface-container border border-outline-variant/30 rounded-lg text-on-surface font-body" />
          <button onClick={() => handleSubmit('wrong')}
            className="px-2 py-1 text-[9px] bg-error text-on-error rounded-lg font-label">Submit</button>
        </div>
      )}
    </div>
  )
}


export default function ReportsScreen() {
  const { chartDigest, hasChart, sessionId, birthData, lifeReport, setLifeReport, isRectified, researchFindings, setResearchFindings } = useStore()
  const [activeTab, setActiveTab] = useState('life')
  const [dashaTable, setDashaTable] = useState(null)
  const [loading, setLoading] = useState('')
  const [error, setError] = useState(null)
  const [translatedReport, setTranslatedReport] = useState(null)
  const [translateLang, setTranslateLang] = useState('')
  const [translating, setTranslating] = useState(false)

  const dob = chartDigest?.dob || ''
  const name = chartDigest?.name || 'Native'
  const lagna = chartDigest?.lagna || chartDigest?.ascendant || ''

  const lifeTriggered = useRef(false)

  // Auto-fetch dasha table + research + auto-generate 20-Year report
  useEffect(() => {
    if (chartDigest && hasChart) {
      // Dasha table — instant, no LLM
      if (!dashaTable) {
        getDashaTable({ chart_data: chartDigest, dob }).then(setDashaTable).catch(() => {})
      }
      // Research findings — with dasha table for timing predictions
      if (!researchFindings) {
        getDashaTable({ chart_data: chartDigest, dob }).then(dashaData => {
          const enrichedChart = { ...chartDigest }
          if (dashaData?.dasha_table) enrichedChart.dasha_table = dashaData.dasha_table
          import('../lib/api').then(({ analyzeResearch }) => {
            analyzeResearch({
              chart_data: enrichedChart,
              dob,
              gender: birthData?.gender,
            }).then(setResearchFindings).catch(() => {})
          })
        }).catch(() => {
          // Fallback without dasha table
          import('../lib/api').then(({ analyzeResearch }) => {
            analyzeResearch({ chart_data: chartDigest, dob, gender: birthData?.gender })
              .then(setResearchFindings).catch(() => {})
          })
        })
      }
      // 20-Year Life Report — auto-trigger ONCE (the primary report)
      if (!lifeReport && !loading && !lifeTriggered.current) {
        lifeTriggered.current = true
        handleGenerateLife()
      }
    }
  }, [chartDigest, hasChart])

  const handleGenerateLife = async () => {
    if (!chartDigest || loading) return
    setLoading('life')
    setError(null)
    try {
      const gender = birthData?.gender || undefined
      const data = await generateLifeReport({ chart_data: chartDigest, dob, name, gender, session_id: sessionId })
      setLifeReport(data)
      setActiveTab('life')
    } catch (e) {
      const msg = e?.response?.data?.detail || e?.message || 'Unknown error'
      if (msg.includes('timeout') || e?.code === 'ECONNABORTED') {
        setError('Report is taking longer than expected. It may still be generating — try again in 1 minute.')
      } else {
        setError(`Report generation failed: ${msg.slice(0, 150)}`)
      }
      console.error('Life report error:', e)
    } finally {
      setLoading('')
    }
  }

  const downloadFile = (content, filename, type = 'text/markdown') => {
    const blob = new Blob([content], { type })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    a.click()
    URL.revokeObjectURL(url)
  }

  if (!hasChart) {
    return (
      <div className="p-4 max-w-lg mx-auto">
        <div className="text-center py-12 bg-surface-container-low rounded-2xl">
          <FileText size={40} className="mx-auto text-on-surface-variant/30 mb-3" />
          <p className="text-on-surface-variant text-sm font-body">No chart computed yet.</p>
          <p className="text-on-surface-variant/50 text-xs mt-1 font-body">Go to Birth Entry to cast your chart first.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="p-4 max-w-lg mx-auto pb-24">
      {/* Header */}
      <div className="mb-4">
        <h1 className="text-lg font-serif font-bold text-on-surface flex items-center gap-2">
          <OmIcon size={18} className="text-primary/60" />
          Vedic Astrology Report
        </h1>
        <p className="text-xs text-on-surface-variant font-body">
          {lagna} Lagna · {name} · DOB: {dob}
        </p>
      </div>

      {/* Soul Banner */}
      {lifeReport?.soul_banner && (
        <div className="mb-4 p-4 bg-tertiary-container/10 rounded-xl border-2 border-tertiary/40">
          <p className="text-xs font-semibold text-tertiary font-label mb-1">{lifeReport.soul_banner.title}</p>
          <p className="text-[12px] text-on-surface-variant leading-relaxed font-body">{lifeReport.soul_banner.description}</p>
        </div>
      )}

      {/* Metrics Row — dynamic from actual chart data */}
      {(lifeReport || chartDigest) && (
        <div className="grid grid-cols-3 gap-2 mb-4">
          <div className="p-2.5 bg-surface-container-low rounded-xl text-center border border-outline-variant/20">
            <p className="text-sm font-semibold text-tertiary font-serif">
              {/* Current MD from dasha table or active_dasha */}
              {lifeReport?.dasha_table?.mahadashas?.find(m => m.is_current)?.lord
                || chartDigest?.active_dasha?.maha_dasha || '—'}
            </p>
            <p className="text-[9px] text-on-surface-variant font-label mt-0.5">Current MD</p>
          </div>
          <div className="p-2.5 bg-surface-container-low rounded-xl text-center border border-outline-variant/20">
            <p className="text-sm font-semibold text-secondary font-serif">
              {/* Current AD */}
              {lifeReport?.dasha_table?.mahadashas?.find(m => m.is_current)
                ?.antardashas?.find(a => a.is_current)?.lord
                || chartDigest?.active_dasha?.antar_dasha || '—'}
            </p>
            <p className="text-[9px] text-on-surface-variant font-label mt-0.5">Current AD</p>
          </div>
          <div className="p-2.5 bg-surface-container-low rounded-xl text-center border border-outline-variant/20">
            <p className="text-sm font-semibold text-primary font-serif">
              {lifeReport?.chart_summary?.yogas?.[0]?.name
                || chartDigest?.yogas?.[0]?.name || '—'}
            </p>
            <p className="text-[9px] text-on-surface-variant font-label mt-0.5">Key Yoga</p>
          </div>
        </div>
      )}

      {/* Interactive Research Validation — user confirms/denies predictions */}
      {researchFindings && (
        <ResearchValidation researchFindings={researchFindings} />
      )}

      {/* Rectified badge if applicable */}
      {isRectified && (
        <div className="mb-4 p-2.5 bg-tertiary-container/15 rounded-xl border border-tertiary/20 flex items-center gap-2">
          <CheckCircle size={12} className="text-tertiary flex-shrink-0" />
          <span className="text-[10px] text-tertiary font-label font-bold">
            Chart rectified — report uses corrected birth time{birthData?.tob ? ` (${birthData.tob})` : ''}
          </span>
        </div>
      )}

      {/* Download / Regenerate Buttons */}
      <div className="flex gap-2 mb-4">
        {!lifeReport ? (
          <button
            onClick={handleGenerateLife}
            disabled={!!loading}
            className="flex-1 p-3 rounded-xl bg-primary text-on-primary text-sm font-medium font-label hover:opacity-90 transition-all disabled:opacity-50 flex items-center justify-center gap-2"
          >
            {loading === 'life' ? (
              <><Loader2 size={14} className="animate-spin" />Generating (2-3 min)...</>
            ) : (
              <><BarChart3 size={14} />Generate 20-Year Life Report</>
            )}
          </button>
        ) : (
          <>
            <button
              onClick={() => downloadFile(lifeReport.report_text, `life_report_${lagna}_${dob}.md`)}
              className="flex-1 p-2.5 rounded-xl bg-tertiary text-on-tertiary text-xs font-medium font-label flex items-center justify-center gap-1.5"
            >
              <Download size={12} />Download .md
            </button>
            <button
              onClick={() => downloadFile(JSON.stringify(lifeReport, null, 2), `life_report_${lagna}_${dob}.json`, 'application/json')}
              className="flex-1 p-2.5 rounded-xl bg-surface-container text-on-surface text-xs font-medium font-label flex items-center justify-center gap-1.5 border border-outline-variant/30"
            >
              <Download size={12} />Download .json
            </button>
            <button
              onClick={async () => {
                try {
                  const data = await exportChartData({ chart_data: chartDigest, dob, name })
                  downloadFile(JSON.stringify(data, null, 2), `chart_export_${lagna}_${dob}.json`, 'application/json')
                } catch(e) {}
              }}
              className="p-2.5 rounded-xl bg-surface-container text-on-surface text-xs font-medium font-label flex items-center justify-center border border-outline-variant/30"
            >
              <Download size={12} />
            </button>
          </>
        )}
      </div>

      {/* Translate Report */}
      {lifeReport && (
        <div className="flex gap-2 mb-4 items-center">
          <select
            value={translateLang}
            onChange={e => setTranslateLang(e.target.value)}
            className="text-xs px-2 py-1.5 bg-surface-container border border-outline-variant/30 rounded-lg text-on-surface-variant font-label"
          >
            <option value="">Translate report to...</option>
            {LANGUAGES.filter(l => l.code !== 'en').map(l => (
              <option key={l.code} value={l.code}>{l.native} ({l.label})</option>
            ))}
          </select>
          <button
            onClick={async () => {
              if (!translateLang || translating) return
              setTranslating(true)
              try {
                const result = await translateReport({ report_text: lifeReport.report_text, lang: translateLang })
                setTranslatedReport(result.translated)
              } catch(e) {
                setError('Translation failed: ' + (e.message || ''))
              } finally { setTranslating(false) }
            }}
            disabled={!translateLang || translating}
            className="px-3 py-1.5 bg-secondary text-on-secondary text-xs rounded-lg font-label font-medium disabled:opacity-50 flex items-center gap-1"
          >
            {translating ? <><Loader2 size={10} className="animate-spin" />Translating...</> : 'Translate'}
          </button>
          {translatedReport && (
            <button
              onClick={() => setTranslatedReport(null)}
              className="text-[10px] text-on-surface-variant underline"
            >
              Show English
            </button>
          )}
        </div>
      )}

      {error && <p className="text-error text-xs mb-3 p-2 bg-error-container/20 rounded-lg font-body">{error}</p>}

      {/* Tab Switcher */}
      {(lifeReport || dashaTable) && (
        <div className="flex gap-1 mb-3 bg-surface-container rounded-xl p-1">
          {lifeReport && (
            <button onClick={() => setActiveTab('life')}
              className={`flex-1 py-2 px-3 rounded-lg text-xs font-label font-medium transition-all ${
                activeTab === 'life' ? 'bg-primary text-on-primary shadow-sm' : 'text-on-surface-variant hover:bg-surface-container-high'
              }`}>
              20-Year Prediction
            </button>
          )}
          <button onClick={() => setActiveTab('dasha')}
            className={`flex-1 py-2 px-3 rounded-lg text-xs font-label font-medium transition-all ${
              activeTab === 'dasha' ? 'bg-primary text-on-primary shadow-sm' : 'text-on-surface-variant hover:bg-surface-container-high'
            }`}>
            Dasha Table
          </button>
          {lifeReport?.extraction_analysis && (
            <button onClick={() => setActiveTab('extraction')}
              className={`flex-1 py-2 px-3 rounded-lg text-xs font-label font-medium transition-all ${
                activeTab === 'extraction' ? 'bg-primary text-on-primary shadow-sm' : 'text-on-surface-variant hover:bg-surface-container-high'
              }`}>
              Analysis
            </button>
          )}
        </div>
      )}

      {/* Loading State */}
      {loading === 'life' && (
        <div className="p-6 bg-surface-container-low rounded-xl border border-outline-variant/20 mb-4">
          <VedicLoader
            text="Consulting 186 classical texts for your 20-year prediction..."
            size="lg"
          />
          <div className="mt-4 space-y-1 text-xs text-on-surface-variant/60 font-body text-center">
            <p>Stage 1: Extracting chart patterns (D9, BAV, Jaimini, Shadbala)...</p>
            <p>Stage 2: Generating 5-domain predictions with star ratings...</p>
            <p className="text-[10px]">This takes 2-3 minutes for a complete analysis.</p>
          </div>
          <div className="flex gap-1 mt-3">
            <div className="h-1 flex-1 rounded bg-primary animate-pulse" />
            <div className="h-1 flex-1 rounded bg-primary/30" />
            <div className="h-1 flex-1 rounded bg-primary/10" />
          </div>
        </div>
      )}

      {/* Life Report Content */}
      {activeTab === 'life' && lifeReport && (
        <div className="bg-surface-container-lowest rounded-2xl shadow-card overflow-hidden">
          {/* Chart Fingerprints — full domain summaries */}
          {lifeReport.chart_fingerprints && (
            <div className="p-3 bg-surface-container border-b border-outline-variant/20">
              <p className="text-[10px] font-label font-semibold text-on-surface-variant uppercase tracking-wider mb-3">Chart Fingerprints</p>
              <div className="space-y-2">
                {Object.entries(lifeReport.chart_fingerprints).map(([domain, fp]) => (
                  <details key={domain} className="group">
                    <summary className="flex items-center gap-2 cursor-pointer py-1">
                      <span className={`text-xs font-semibold font-label capitalize px-2 py-0.5 rounded-md ${
                        domain === 'career' ? 'bg-primary/10 text-primary' :
                        domain === 'marriage' ? 'bg-secondary/10 text-secondary' :
                        domain === 'children' ? 'bg-tertiary/10 text-tertiary' :
                        domain === 'finance' ? 'bg-amber-100 text-amber-800' :
                        'bg-red-50 text-red-800'
                      }`}>{domain}</span>
                      <span className="text-[10px] text-on-surface-variant/50 group-open:hidden">
                        {fp.split('.')[0]}...
                      </span>
                    </summary>
                    <div className="mt-1 ml-1 pl-3 border-l-2 border-outline-variant/20">
                      {fp.split('. ').filter(Boolean).map((sentence, i) => (
                        <p key={i} className="text-[11px] text-on-surface-variant font-body leading-relaxed mb-1">
                          • {sentence.trim()}{sentence.endsWith('.') ? '' : '.'}
                        </p>
                      ))}
                    </div>
                  </details>
                ))}
              </div>
            </div>
          )}

          {/* Report Body — show translated version if available */}
          {translatedReport && (
            <div className="px-4 py-1 bg-secondary-container/20 text-[10px] text-secondary font-label">
              Translated to {LANGUAGES.find(l => l.code === translateLang)?.native || translateLang}
            </div>
          )}
          <div className="p-4">
            <ReactMarkdown components={createReportMarkdown(`${lagna}_${dob}`, lagna, dob)}>
              {translatedReport || lifeReport.report_text}
            </ReactMarkdown>
          </div>

          {/* Footer */}
          <div className="p-3 bg-surface-container border-t border-outline-variant/20 text-center">
            <p className="text-[10px] text-on-surface-variant/60 font-body leading-relaxed">
              Vedic Astrology Deep Report · {lagna} Lagna · {name} · {dob}<br/>
              Two-stage analysis: Extraction ({(lifeReport.extraction_analysis || '').length} chars) → Prediction ({(lifeReport.report_text || '').length} chars)<br/>
              Based on Vimshottari Dasha · Jaimini Karakas · Ashtakavarga · Shadbala · Navamsa · Spectrum (186 texts)
            </p>
          </div>
        </div>
      )}

      {/* Extraction Analysis Tab */}
      {activeTab === 'extraction' && lifeReport?.extraction_analysis && (
        <div className="bg-surface-container-lowest rounded-2xl shadow-card p-4">
          <p className="text-xs font-label font-semibold text-primary mb-2">Stage 1: Chart Data Extraction</p>
          <p className="text-[10px] text-on-surface-variant/60 mb-3 font-body">
            This is what the AI extracted from your chart JSON before generating predictions. It serves as ground truth — no hallucination.
          </p>
          <div className="prose prose-sm max-w-none">
            <ReactMarkdown components={createReportMarkdown(`${lagna}_${dob}`, lagna, dob)}>
              {lifeReport.extraction_analysis}
            </ReactMarkdown>
          </div>
        </div>
      )}

      {/* Dasha Table */}
      {activeTab === 'dasha' && dashaTable && (
        <div className="bg-surface-container-lowest rounded-2xl shadow-card p-4">
          <div className="flex items-center justify-between mb-3">
            <span className="text-sm font-serif font-bold text-on-surface">Lifetime Dasha Table</span>
            <button
              onClick={() => downloadFile(JSON.stringify(dashaTable, null, 2), `dasha_table_${lagna}_${dob}.json`, 'application/json')}
              className="px-2 py-1 bg-surface-container text-on-surface-variant text-[10px] rounded-lg hover:bg-surface-container-high flex items-center gap-1 border border-outline-variant/20"
            >
              <Download size={10} />JSON
            </button>
          </div>
          <p className="text-[10px] text-on-surface-variant mb-3 font-body">
            {dashaTable.lagna} Lagna · Birth: {dashaTable.birth_date} · Age: {dashaTable.current_age} · Yogakarakas: {(dashaTable.yogakarakas || []).join(', ') || 'None'}
          </p>

          <div className="space-y-1.5 max-h-[500px] overflow-y-auto">
            {(dashaTable.mahadashas || []).map((md, i) => (
              <details key={i} open={md.is_current} className={`rounded-xl border overflow-hidden ${
                md.is_current ? 'bg-tertiary-container/10 border-tertiary/30' : 'bg-surface-container-low border-outline-variant/20'
              }`}>
                <summary className="p-2.5 cursor-pointer flex items-center justify-between text-xs">
                  <span className="font-semibold text-on-surface font-serif flex items-center gap-1.5">
                    {md.lord} MD ({md.years}y)
                    {md.is_yogakaraka && <span className="px-1 bg-tertiary text-on-tertiary text-[7px] rounded font-label">YK</span>}
                    {md.is_current && <span className="px-1 bg-tertiary text-on-tertiary text-[7px] rounded font-label">NOW</span>}
                  </span>
                  <span className="text-[10px] text-on-surface-variant font-body">
                    {md.start_date?.slice(0,7)} → {md.end_date?.slice(0,7)}
                  </span>
                </summary>
                {md.antardashas && (
                  <div className="px-2.5 pb-2.5 grid grid-cols-3 gap-1.5">
                    {md.antardashas.map((ad, j) => (
                      <div key={j} className={`px-2 py-1.5 rounded-lg text-[9px] font-body ${
                        ad.is_current ? 'bg-tertiary/20 text-on-surface font-bold ring-1 ring-tertiary/40' : 'bg-surface-container text-on-surface-variant'
                      }`}>
                        <div className="font-label font-medium text-[10px]">{ad.lord} AD</div>
                        <div className="text-[8px] mt-0.5">{ad.start_date?.slice(0,7)} → {ad.end_date?.slice(0,7)}</div>
                        <div className="text-[8px] opacity-70">{ad.months}m</div>
                      </div>
                    ))}
                  </div>
                )}
              </details>
            ))}
          </div>
        </div>
      )}

      {/* Empty state */}
      {!lifeReport && !loading && (
        <div className="text-center py-8 bg-surface-container-low rounded-2xl">
          <VedicLoader text="Preparing your 20-year prediction..." size="sm" />
        </div>
      )}
    </div>
  )
}
