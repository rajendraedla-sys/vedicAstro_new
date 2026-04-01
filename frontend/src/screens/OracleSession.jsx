import { useState, useEffect, useRef } from 'react'
import { useStore } from '../store'
import { postChat, createChatSession } from '../lib/api'
import { Send, Loader2, Sparkles } from 'lucide-react'
import ReactMarkdown from 'react-markdown'

export default function OracleSession() {
  const { chartDigest, hasChart, birthData, sessionId, chatSessionId, chatMessages, setChatSession, addChatMessage } = useStore()
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [suggestions, setSuggestions] = useState([])
  const [error, setError] = useState(null)
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)
  const initRef = useRef(false)

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatMessages, loading])

  // Initialize chat session — only if no existing session
  useEffect(() => {
    if (hasChart && chartDigest && !chatSessionId && !initRef.current) {
      initRef.current = true
      initSession()
    } else if (chatSessionId && chatMessages.length > 0) {
      // Restore suggestions from last AI message
      const lastAi = [...chatMessages].reverse().find(m => m.role === 'assistant')
      if (lastAi?.suggestions) setSuggestions(lastAi.suggestions)
    }
  }, [hasChart, chartDigest, chatSessionId])

  const initSession = async () => {
    setLoading(true)
    try {
      const res = await createChatSession(sessionId)
      const newSessionId = res.session_id

      // Send initial greeting with chart context
      const lagna = chartDigest?.lagna || ''
      const name = birthData?.name || 'Native'
      const dob = birthData?.dob || chartDigest?.dob || ''
      const greeting = await postChat(
        newSessionId,
        `I am ${name}, born on ${dob}, ${lagna} Lagna. What do you see in my chart? Give me the most striking observation.`,
        chartDigest,
        sessionId
      )
      const aiMsg = { role: 'assistant', content: greeting.response, sources: greeting.data_sources, intent: greeting.intent, suggestions: greeting.suggestions }
      setChatSession(newSessionId, [aiMsg])
      setSuggestions(greeting.suggestions || [
        'Tell me about my career path',
        'When is the best time for marriage?',
        'What health issues should I watch for?',
        'Am I likely to settle abroad?',
      ])
    } catch (e) {
      setError('Failed to start chat: ' + (e?.response?.data?.detail || e.message))
    } finally {
      setLoading(false)
    }
  }

  const sendMessage = async (text) => {
    if (!text?.trim() || loading) return

    let sid = chatSessionId
    if (!sid) {
      try {
        const res = await createChatSession(sessionId)
        sid = res.session_id
        setChatSession(sid, chatMessages)
      } catch { /* ignore */ }
    }

    const userMsg = { role: 'user', content: text.trim() }
    addChatMessage(userMsg)
    setInput('')
    setLoading(true)
    setError(null)

    try {
      const res = await postChat(sid || sessionId, text.trim(), chartDigest, sessionId)
      const aiMsg = {
        role: 'assistant',
        content: res.response,
        sources: res.data_sources || [],
        intent: res.intent,
        topic: res.topic,
        suggestions: res.suggestions || [],
      }
      addChatMessage(aiMsg)
      setSuggestions(res.suggestions || [])
    } catch (e) {
      const msg = e?.response?.data?.detail || e.message || 'Chat failed'
      setError(msg)
      addChatMessage({ role: 'system', content: `Error: ${msg}` })
    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }

  const handleConfirm = async (prediction, answer) => {
    const feedback = answer === 'yes'
      ? 'Yes, that observation is accurate for my life.'
      : answer === 'partial'
      ? 'That is partially correct — some parts match, some don\'t.'
      : 'No, that doesn\'t match my experience. What else do you see?'
    await sendMessage(feedback)
  }

  if (!hasChart) {
    return (
      <div className="min-h-screen bg-surface flex items-center justify-center px-4 pt-16">
        <div className="text-center">
          <Sparkles size={32} className="text-primary mx-auto mb-3" />
          <p className="text-on-surface font-headline text-lg mb-2">Oracle requires a chart</p>
          <p className="text-on-surface-variant text-sm font-body">Compute your birth chart first to start the conversation.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-surface flex flex-col max-w-lg mx-auto">
      {/* Header */}
      <div className="px-4 pt-16 pb-2 border-b border-outline-variant/10">
        <div className="flex items-center gap-2">
          <Sparkles size={16} className="text-primary" />
          <h1 className="text-sm font-headline font-semibold text-on-surface">Vedic Oracle</h1>
        </div>
        <p className="text-[10px] text-on-surface-variant font-label">
          {chartDigest?.lagna} Lagna · {birthData?.name || 'Native'} · Powered by chart data + RAG + research engine
        </p>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-3 space-y-3">
        {chatMessages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[88%] rounded-2xl px-4 py-3 ${
              msg.role === 'user'
                ? 'bg-primary text-on-primary rounded-br-sm'
                : msg.role === 'system'
                ? 'bg-error-container/20 border border-error/20 rounded-bl-sm'
                : 'bg-surface-container-low border border-outline-variant/15 rounded-bl-sm shadow-sm'
            }`}>
              {msg.role === 'assistant' ? (
                <div>
                  <div className="text-[13px] text-on-surface font-body leading-relaxed">
                    <ReactMarkdown
                      components={{
                        p: ({children}) => <p className="mb-2 last:mb-0">{children}</p>,
                        strong: ({children}) => <strong className="font-semibold text-primary">{children}</strong>,
                        li: ({children}) => <li className="text-[12px] mb-1">{children}</li>,
                        ul: ({children}) => <ul className="list-disc list-inside my-1 space-y-0.5">{children}</ul>,
                      }}
                    >{msg.content}</ReactMarkdown>
                  </div>
                  {/* Source badges */}
                  {msg.sources?.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-2 pt-2 border-t border-outline-variant/10">
                      {msg.sources.slice(0, 5).map((s, j) => (
                        <span key={j} className="text-[8px] px-1.5 py-0.5 bg-primary-container/20 text-primary rounded-full font-label">
                          {s}
                        </span>
                      ))}
                    </div>
                  )}
                  {/* Inline feedback */}
                  {(msg.intent === 'prediction' || msg.intent === 'timing' || msg.intent === 'declaration') && (
                    <div className="flex gap-1.5 mt-2 pt-2 border-t border-outline-variant/10">
                      <span className="text-[9px] text-on-surface-variant font-label mr-1">Accurate?</span>
                      {['yes', 'partial', 'no'].map(a => (
                        <button key={a} onClick={() => handleConfirm(msg.content, a)}
                          className={`px-2 py-0.5 text-[9px] rounded-full font-label transition-colors ${
                            a === 'yes' ? 'bg-tertiary-container/20 text-tertiary hover:bg-tertiary-container/40' :
                            a === 'partial' ? 'bg-secondary-container/20 text-secondary hover:bg-secondary-container/40' :
                            'bg-error-container/20 text-error hover:bg-error-container/40'
                          }`}>
                          {a === 'yes' ? 'Yes' : a === 'partial' ? 'Partly' : 'No'}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <p className="text-[13px] font-body">{msg.content}</p>
              )}
            </div>
          </div>
        ))}

        {/* Typing indicator */}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-surface-container-low border border-outline-variant/15 rounded-2xl rounded-bl-sm px-4 py-3 shadow-sm">
              <div className="flex items-center gap-2">
                <Loader2 size={14} className="animate-spin text-primary" />
                <span className="text-xs text-on-surface-variant font-body">Analyzing your chart...</span>
              </div>
            </div>
          </div>
        )}

        {error && !chatMessages.find(m => m.role === 'system') && (
          <div className="bg-error-container/20 rounded-xl p-3">
            <p className="text-error text-xs font-body">{error}</p>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Suggestion chips */}
      {suggestions.length > 0 && !loading && (
        <div className="px-4 pb-2 flex flex-wrap gap-1.5 overflow-x-auto">
          {suggestions.slice(0, 4).map((s, i) => (
            <button
              key={i}
              onClick={() => sendMessage(s)}
              className="flex-shrink-0 px-3 py-1.5 bg-surface-container border border-outline-variant/20 rounded-full text-[11px] text-on-surface-variant font-body hover:bg-primary-container/20 hover:text-primary hover:border-primary/20 transition-all"
            >
              {s.length > 40 ? s.slice(0, 37) + '...' : s}
            </button>
          ))}
        </div>
      )}

      {/* Input */}
      <div className="px-4 pb-20 pt-2 bg-surface border-t border-outline-variant/10">
        <div className="flex gap-2">
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendMessage(input)}
            placeholder="Ask about career, marriage, health, timing..."
            className="flex-1 px-4 py-3 bg-surface-container border border-outline-variant/30 rounded-xl text-on-surface text-sm font-body placeholder:text-on-surface-variant/50 focus:outline-none focus:border-primary transition-colors"
            disabled={loading}
          />
          <button
            onClick={() => sendMessage(input)}
            disabled={!input.trim() || loading}
            className="px-4 py-3 btn-primary rounded-xl disabled:opacity-40 transition-opacity"
          >
            <Send size={16} />
          </button>
        </div>
      </div>
    </div>
  )
}
