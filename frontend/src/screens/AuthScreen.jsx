import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useStore } from '../store'
import { authLinkEmail, authLookupEmail, authLoadSession, authDeleteSession } from '../lib/api'
import { Mail, Plus, Trash2, Loader2, Star, Calendar, ChevronRight, LogIn, User } from 'lucide-react'

export default function AuthScreen() {
  const navigate = useNavigate()
  const { sessionId, userEmail, setUserEmail, setSavedCharts, savedCharts, loadSavedChart, resetSession, hasChart } = useStore()

  const [email, setEmail] = useState(userEmail || '')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [sessions, setSessions] = useState(savedCharts || [])
  const [loggedIn, setLoggedIn] = useState(!!userEmail)

  const handleLookup = async () => {
    if (!email || !email.includes('@')) { setError('Enter a valid email'); return }
    setLoading(true); setError(null)
    try {
      const res = await authLookupEmail({ email })
      if (res.found) {
        setSessions(res.sessions || [])
        setSavedCharts(res.sessions || [])
        setUserEmail(email)
        setLoggedIn(true)
      } else {
        // New user — no sessions yet
        setSessions([])
        setUserEmail(email)
        setLoggedIn(true)
      }
    } catch (e) {
      setError(e?.response?.data?.detail || 'Lookup failed')
    } finally { setLoading(false) }
  }

  const handleSaveCurrent = async () => {
    if (!hasChart) { setError('Compute a chart first'); return }
    setLoading(true); setError(null)
    try {
      const res = await authLinkEmail({ email, session_id: sessionId, name: useStore.getState().birthData?.name || '' })
      if (res.status === 'error') {
        setError(res.error)
      } else {
        // Refresh sessions list
        const lookup = await authLookupEmail({ email })
        setSessions(lookup.sessions || [])
        setSavedCharts(lookup.sessions || [])
      }
    } catch (e) {
      setError(e?.response?.data?.detail || 'Save failed')
    } finally { setLoading(false) }
  }

  const handleLoadSession = async (sid) => {
    setLoading(true); setError(null)
    try {
      const data = await authLoadSession(sid)
      loadSavedChart(data)
      navigate('/chart')
    } catch (e) {
      setError(e?.response?.data?.detail || 'Failed to load session')
    } finally { setLoading(false) }
  }

  const handleDelete = async (sid) => {
    if (!confirm('Delete this chart? Reports will also be deleted.')) return
    setLoading(true)
    try {
      await authDeleteSession(sid, email)
      const updated = sessions.filter(s => s.session_id !== sid)
      setSessions(updated)
      setSavedCharts(updated)
    } catch (e) {
      setError(e?.response?.data?.detail || 'Delete failed')
    } finally { setLoading(false) }
  }

  const handleNewChart = () => {
    if (sessions.length >= 5) {
      setError('Maximum 5 charts. Delete one to create a new one.')
      return
    }
    resetSession()
    navigate('/birth')
  }

  return (
    <div className="min-h-screen bg-surface px-4 max-w-lg mx-auto pt-20 pb-24">
      <div className="text-center mb-6">
        <div className="w-14 h-14 mx-auto mb-3 rounded-full bg-primary-container flex items-center justify-center">
          <User size={24} className="text-on-primary-container" />
        </div>
        <h1 className="text-xl font-headline font-bold text-on-surface">Your Charts</h1>
        <p className="text-xs text-on-surface-variant font-body mt-1">
          Save up to 5 horoscopes. Access from any device.
        </p>
      </div>

      {/* Login / Email Entry */}
      {!loggedIn ? (
        <div className="bg-surface-container-low rounded-2xl p-6 mb-4 shadow-card">
          <div className="flex items-center gap-3 mb-4">
            <Mail size={18} className="text-primary" />
            <p className="text-on-surface font-body text-sm">Enter your email to access saved charts</p>
          </div>
          <div className="flex gap-2 mb-3">
            <input
              type="email"
              placeholder="your@email.com"
              value={email}
              onChange={e => setEmail(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleLookup()}
              className="flex-1 px-4 py-3 bg-surface-container border border-outline-variant/30 rounded-xl text-on-surface text-sm font-body focus:outline-none focus:border-primary"
            />
            <button
              onClick={handleLookup}
              disabled={loading}
              className="px-5 py-3 btn-primary text-sm flex items-center gap-1.5"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <LogIn size={14} />}
              Go
            </button>
          </div>
          <p className="text-[10px] text-on-surface-variant/60 font-label text-center">
            No password needed. Just your email to identify your charts.
          </p>
        </div>
      ) : (
        <>
          {/* Logged in header */}
          <div className="flex items-center justify-between mb-4 px-1">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-full bg-tertiary-container flex items-center justify-center">
                <span className="text-on-tertiary-container text-xs font-bold uppercase">{email[0]}</span>
              </div>
              <div>
                <p className="text-xs text-on-surface font-label font-medium">{email}</p>
                <p className="text-[10px] text-on-surface-variant">{sessions.length}/5 charts saved</p>
              </div>
            </div>
            <button onClick={() => { setLoggedIn(false); setUserEmail(null) }}
              className="text-[10px] text-on-surface-variant hover:text-error transition-colors">
              Sign out
            </button>
          </div>

          {/* Save current chart (if not saved) */}
          {hasChart && !sessions.find(s => s.session_id === sessionId) && (
            <button
              onClick={handleSaveCurrent}
              disabled={loading}
              className="w-full mb-4 p-3 bg-primary-container/20 border border-primary/20 rounded-xl text-sm text-primary font-label font-medium flex items-center justify-center gap-2 hover:bg-primary-container/30 transition-colors"
            >
              <Star size={14} /> Save Current Chart
            </button>
          )}

          {/* Chart list */}
          <div className="space-y-2 mb-4">
            {sessions.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-on-surface-variant text-sm font-body mb-2">No saved charts yet</p>
                <p className="text-on-surface-variant/60 text-xs">Create your first horoscope below</p>
              </div>
            ) : (
              sessions.map((s) => (
                <div
                  key={s.session_id}
                  className={`bg-surface-container-low rounded-xl border p-4 flex items-center justify-between transition-all ${
                    s.session_id === sessionId ? 'border-primary/40 bg-primary-container/10' : 'border-outline-variant/20 hover:border-outline-variant/40'
                  }`}
                >
                  <button
                    onClick={() => handleLoadSession(s.session_id)}
                    className="flex-1 text-left flex items-center gap-3"
                  >
                    <div className="w-10 h-10 rounded-full bg-primary-container/30 flex items-center justify-center">
                      <span className="text-primary text-xs font-headline font-bold">
                        {s.lagna?.[0] || s.name?.[0] || '?'}
                      </span>
                    </div>
                    <div>
                      <p className="text-sm text-on-surface font-body font-medium">
                        {s.name || 'Unknown'}{s.lagna ? ` — ${s.lagna} Lagna` : ''}
                      </p>
                      <div className="flex items-center gap-2 mt-0.5">
                        <span className="text-[10px] text-on-surface-variant flex items-center gap-0.5">
                          <Calendar size={9} /> {s.dob || 'No DOB'}
                        </span>
                        {s.has_report && (
                          <span className="text-[9px] bg-tertiary-container/30 text-tertiary px-1.5 py-0.5 rounded-full">Report</span>
                        )}
                        {s.session_id === sessionId && (
                          <span className="text-[9px] bg-primary-container text-primary px-1.5 py-0.5 rounded-full font-bold">Current</span>
                        )}
                      </div>
                    </div>
                    <ChevronRight size={14} className="text-on-surface-variant/40 ml-auto" />
                  </button>
                  <button
                    onClick={(e) => { e.stopPropagation(); handleDelete(s.session_id) }}
                    className="ml-2 p-2 text-on-surface-variant/40 hover:text-error transition-colors"
                    title="Delete this chart"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              ))
            )}
          </div>

          {/* New chart button */}
          <button
            onClick={handleNewChart}
            disabled={sessions.length >= 5}
            className="w-full py-3 btn-primary text-sm flex items-center justify-center gap-2 disabled:opacity-40"
          >
            <Plus size={14} />
            {sessions.length >= 5 ? 'Max 5 Charts — Delete One First' : 'New Chart'}
          </button>
        </>
      )}

      {error && (
        <div className="mt-4 p-3 bg-error-container/30 rounded-xl">
          <p className="text-error text-xs font-body">{error}</p>
        </div>
      )}
    </div>
  )
}
