import { useEffect } from 'react'
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom'
import { useStore } from './store'
import { getSessionState } from './lib/api'
import ErrorBoundary from './components/ErrorBoundary'
import Nav from './components/Nav'
import TrustMeter from './components/TrustMeter'
import BirthEntry from './screens/BirthEntry'
import ChartScreen from './screens/ChartScreen'
import OracleSession from './screens/OracleSession'
import NadiSession from './screens/NadiSession'
import HomeDashboard from './screens/HomeDashboard'
import NameAnalysisScreen from './screens/NameAnalysisScreen'
import ReportsScreen from './screens/ReportsScreen'
import AuthScreen from './screens/AuthScreen'

// Routes without header/nav (full screen experiences)
const FULLSCREEN_ROUTES = ['/birth', '/name-analysis']

function AppContent() {
  const { pathname } = useLocation()
  const { trustScore } = useStore()
  const isFullscreen = FULLSCREEN_ROUTES.includes(pathname)

  return (
    <div className="min-h-screen bg-surface flex flex-col">
      {!isFullscreen && <TrustMeter score={trustScore} />}
      <main className={`flex-1 overflow-auto ${isFullscreen ? '' : 'pt-16 pb-20'}`}>
        <Routes>
          {/* Auth is the landing page */}
          <Route path="/" element={<Navigate to="/auth" replace />} />
          <Route path="/auth" element={<AuthScreen />} />
          <Route path="/birth" element={<BirthEntry />} />
          <Route path="/chart" element={<ChartScreen />} />
          <Route path="/reports" element={<ReportsScreen />} />
          <Route path="/chat" element={<OracleSession />} />
          {/* Legacy routes */}
          <Route path="/home" element={<Navigate to="/auth" replace />} />
          <Route path="/oracle" element={<Navigate to="/chat" replace />} />
          <Route path="/forecast" element={<Navigate to="/chat" replace />} />
          <Route path="/feedback" element={<Navigate to="/reports" replace />} />
          <Route path="/nadi" element={<NadiSession />} />
          <Route path="/name-analysis" element={<NameAnalysisScreen />} />
          <Route path="/story" element={<Navigate to="/chart" replace />} />
        </Routes>
      </main>
      {!isFullscreen && <Nav />}
    </div>
  )
}

export default function App() {
  const { sessionId, hydrateFromServer } = useStore()

  useEffect(() => {
    getSessionState(sessionId)
      .then(state => hydrateFromServer(state))
      .catch(() => {})
  }, [sessionId])

  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <ErrorBoundary>
        <AppContent />
      </ErrorBoundary>
    </BrowserRouter>
  )
}
