import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { useStore } from '../store'
import { generatePrediction, listPredictions, researchYoga } from '../lib/api'
import { connectWs, sendWsMessage, closeWs } from '../lib/websocket'
import { Zap, ChevronDown, ChevronUp, BookOpen, Loader2, RefreshCw } from 'lucide-react'

export default function OracleSession() {
  const navigate = useNavigate()
  const { sessionId, trustScore, setTrustScore, hasChart, chartDigest, addPrediction, setPredictions, predictions } = useStore()
  const [streamText, setStreamText] = useState('')
  const [isStreaming, setIsStreaming] = useState(false)
  const [ws, setWs] = useState(null)
  const [wsConnected, setWsConnected] = useState(false)
  const [questionId] = useState(() => `q_${Date.now()}`)
  const [inputText, setInputText] = useState('')
  const [expandedPred, setExpandedPred] = useState(null)
  const [isGenerating, setIsGenerating] = useState(false)
  const [researchData, setResearchData] = useState({})
  const [isResearching, setIsResearching] = useState({})
  const streamRef = useRef('')
  const bottomRef = useRef(null)

  useEffect(() => {
    loadPredictions()
    return () => closeWs()
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [streamText, predictions.length])

  const loadPredictions = async () => {
    try {
      const data = await listPredictions(sessionId)
      if (data.predictions) setPredictions(data.predictions)
    } catch {}
  }

  const startSession = () => {
    if (wsConnected && ws) {
      sendDeclaration()
      return
    }
    const newWs = connectWs(
      (token) => {
        streamRef.current += token
        setStreamText(streamRef.current)
      },
      (score) => setTrustScore(score),
      (content, final) => {
        if (final) {
          setIsStreaming(false)
        }
      },
      (predData) => {
        addPrediction(predData)
        setIsGenerating(false)
      },
      (err) => {
        setIsStreaming(false)
        setWsConnected(false)
      }
    )

    newWs.onopen = () => {
      setWsConnected(true)
      setWs(newWs)
      streamRef.current = ''
      setStreamText('')
      setIsStreaming(true)
      sendWsMessage(newWs, { type: 'confirm', session_id: sessionId, question_id: questionId })
    }

    newWs.onclose = () => setWsConnected(false)
  }

  const sendDeclaration = () => {
    if (!ws) return
    streamRef.current = ''
    setStreamText('')
    setIsStreaming(true)
    sendWsMessage(ws, {
      type: 'confirm',
      session_id: sessionId,
      question_id: questionId,
      answer: inputText
    })
    setInputText('')
  }

  const handleAnswer = (answer) => {
    if (!ws || !wsConnected) {
      startSession()
      return
    }
    streamRef.current = ''
    setStreamText('')
    setIsStreaming(true)
    sendWsMessage(ws, {
      type: 'confirm',
      session_id: sessionId,
      question_id: `q_${Date.now()}`,
      answer
    })
  }

  const handleGeneratePrediction = async () => {
    if (!hasChart) return
    setIsGenerating(true)
    try {
      const pred = await generatePrediction(sessionId)
      if (!pred.blocked) {
        addPrediction(pred)
        setTrustScore(pred.trust_score || trustScore)
      } else {
        alert(pred.statement)
      }
    } catch (err) {
      console.error(err)
    } finally {
      setIsGenerating(false)
    }
  }

  const handleResearch = async (yogaId) => {
    if (researchData[yogaId]) { setResearchData(prev => ({ ...prev, [yogaId]: prev[yogaId] ? null : prev[yogaId] })); return }
    setIsResearching(prev => ({ ...prev, [yogaId]: true }))
    try {
      const data = await researchYoga(yogaId, sessionId)
      setResearchData(prev => ({ ...prev, [yogaId]: data }))
    } catch {}
    setIsResearching(prev => ({ ...prev, [yogaId]: false }))
  }

  if (!hasChart) {
    return (
      <div className="min-h-screen pt-20 pb-24 px-4 flex flex-col items-center justify-center text-center">
        <Zap className="text-slate-600 mb-4" size={48} />
        <p className="text-slate-400 mb-2">The oracle needs your chart first.</p>
        <p className="text-slate-500 text-sm mb-4">Enter your birth details to unlock the AI session.</p>
        <button onClick={() => navigate('/birth')} className="px-6 py-3 bg-cosmic-600 rounded-xl text-white text-sm font-medium">Enter birth details</button>
      </div>
    )
  }

  const confidenceGate = trustScore >= 65

  return (
    <div className="min-h-screen pt-14 pb-24 px-4 max-w-lg mx-auto flex flex-col">
      <div className="pt-4 pb-3">
        <h1 className="text-lg font-semibold text-slate-200">Oracle Session</h1>
        <div className="flex items-center gap-3">
          <p className="text-xs text-slate-500">Streaming oracle · Confirm to unlock predictions</p>
          <div className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs ${wsConnected ? 'bg-green-500/20 text-green-400' : 'bg-slate-700/50 text-slate-400'}`}>
            <div className={`w-1.5 h-1.5 rounded-full ${wsConnected ? 'bg-green-400 animate-pulse' : 'bg-slate-500'}`} />
            {wsConnected ? 'Live' : 'Offline'}
          </div>
        </div>
      </div>

      {!confidenceGate && (
        <div className="glass-panel p-4 mb-4 border border-cosmic-500/20">
          <div className="flex items-center gap-2 mb-1">
            <Zap size={14} className="text-cosmic-400" />
            <span className="text-xs text-cosmic-400 font-medium">{Math.round(trustScore)}/65 trust needed for predictions</span>
          </div>
          <div className="w-full h-1.5 bg-slate-700 rounded-full overflow-hidden">
            <div
              className="h-full bg-cosmic-500 rounded-full transition-all duration-700"
              style={{ width: `${(trustScore / 65) * 100}%` }}
            />
          </div>
          <p className="text-slate-500 text-xs mt-1.5">Confirm observations to unlock</p>
        </div>
      )}

      {confidenceGate && (
        <div className="glass-panel p-3 mb-4 border border-gold-500/20 flex items-center justify-between">
          <span className="text-gold-400 text-xs font-medium">✦ Predictions Unlocked</span>
          <button
            onClick={handleGeneratePrediction}
            disabled={isGenerating}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-gold-500/20 rounded-lg text-gold-400 text-xs font-medium hover:bg-gold-500/30 transition-all disabled:opacity-50"
          >
            {isGenerating ? <Loader2 size={12} className="animate-spin" /> : <Zap size={12} />}
            {isGenerating ? 'Generating...' : 'Generate Prediction'}
          </button>
        </div>
      )}

      <div className="flex-1 space-y-4 mb-4">
        {streamText && (
          <div className="flex items-start gap-3">
            <div className="w-8 h-8 rounded-full bg-cosmic-600/30 border border-cosmic-500/50 flex items-center justify-center flex-shrink-0 mt-0.5">
              <span className="text-[10px] text-cosmic-400 font-bold">AI</span>
            </div>
            <div className="flex-1 glass-panel p-4">
              <p className={`text-slate-200 text-sm leading-relaxed ${isStreaming ? 'streaming-cursor' : ''}`}>
                {streamText}
              </p>
              {!isStreaming && streamText && (
                <div className="flex gap-2 mt-4">
                  {['Yes', 'Partially', 'No'].map((ans) => (
                    <button
                      key={ans}
                      onClick={() => handleAnswer(ans)}
                      className={`flex-1 py-2 rounded-lg text-xs font-medium border transition-all ${
                        ans === 'Yes' ? 'border-green-500/40 text-green-400 hover:bg-green-500/20' :
                        ans === 'No' ? 'border-red-500/40 text-red-400 hover:bg-red-500/20' :
                        'border-yellow-500/40 text-yellow-400 hover:bg-yellow-500/20'
                      }`}
                    >
                      {ans}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {predictions.map((pred, i) => (
          <motion.div
            key={pred.id || i}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-panel p-4"
          >
            <div className="flex items-start justify-between gap-3">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <div className={`px-2.5 py-0.5 rounded-full text-[10px] font-semibold ${
                    pred.confidence_score >= 75 ? 'bg-green-500/20 text-green-400' :
                    pred.confidence_score >= 50 ? 'bg-yellow-500/20 text-yellow-400' :
                    'bg-slate-600/30 text-slate-400'
                  }`}>
                    {pred.confidence_score?.toFixed(0)}% confidence
                  </div>
                  {pred.timing && (
                    <span className="text-slate-500 text-[10px]">
                      {pred.timing.start} → {pred.timing.end}
                    </span>
                  )}
                </div>
                <p className="text-slate-200 text-sm leading-relaxed">{pred.statement}</p>
                {pred.yogas && pred.yogas.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 mt-2">
                    {pred.yogas.map((y, yi) => (
                      <span key={yi} className="text-[10px] px-2 py-0.5 bg-cosmic-500/20 text-cosmic-400 rounded-full">{y}</span>
                    ))}
                  </div>
                )}
              </div>
              <button
                onClick={() => setExpandedPred(expandedPred === i ? null : i)}
                className="text-slate-500 hover:text-slate-300 transition-colors p-1"
              >
                {expandedPred === i ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
              </button>
            </div>

            <AnimatePresence>
              {expandedPred === i && pred.citations && pred.citations.length > 0 && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  className="overflow-hidden"
                >
                  <div className="border-t border-slate-700/50 mt-3 pt-3 space-y-2">
                    <p className="text-xs text-slate-500 font-medium flex items-center gap-1.5">
                      <BookOpen size={11} /> Classical citations
                    </p>
                    {pred.citations.map((c, ci) => (
                      <div key={ci} className="bg-slate-800/40 rounded-lg p-3">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-gold-400 text-xs font-medium">{c.text}</span>
                          {c.verse && <span className="text-slate-500 text-[10px]">{c.verse}</span>}
                        </div>
                        <p className="text-slate-400 text-xs leading-relaxed">{c.principle}</p>
                      </div>
                    ))}
                    {pred.yogas?.map((yoga, yi) => (
                      <button
                        key={yi}
                        onClick={() => handleResearch(yoga)}
                        disabled={isResearching[yoga]}
                        className="text-xs text-cosmic-400 hover:text-cosmic-300 flex items-center gap-1 transition-colors"
                      >
                        {isResearching[yoga] ? <Loader2 size={10} className="animate-spin" /> : <BookOpen size={10} />}
                        Why do you believe this? ({yoga})
                      </button>
                    ))}
                    {pred.yogas?.map((yoga) => researchData[yoga] && (
                      <div key={yoga} className="bg-cosmic-500/5 border border-cosmic-500/20 rounded-lg p-3 mt-2">
                        <p className="text-cosmic-400 text-xs font-medium mb-1">Research: {yoga}</p>
                        <p className="text-slate-400 text-xs">{researchData[yoga].similar_charts}</p>
                      </div>
                    ))}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        ))}
        <div ref={bottomRef} />
      </div>

      <div className="glass-panel p-3 flex gap-2">
        <input
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && (streamText ? handleAnswer(inputText) : startSession())}
          placeholder={wsConnected ? "Type your response..." : "Start the oracle session..."}
          className="flex-1 bg-transparent text-slate-200 text-sm placeholder:text-slate-600 focus:outline-none"
        />
        <button
          onClick={wsConnected && streamText ? () => handleAnswer(inputText) : startSession}
          disabled={isStreaming}
          className="px-4 py-2 rounded-lg bg-cosmic-600 hover:bg-cosmic-500 text-white text-sm font-medium disabled:opacity-50 transition-all flex items-center gap-1.5"
        >
          {isStreaming ? <Loader2 size={14} className="animate-spin" /> : <Zap size={14} />}
          {wsConnected ? 'Send' : 'Begin'}
        </button>
      </div>
    </div>
  )
}
