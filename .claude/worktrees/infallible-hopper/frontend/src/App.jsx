import { useEffect } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useStore } from './store'
import { getSessionState } from './lib/api'
import Nav from './components/Nav'
import TrustMeter from './components/TrustMeter'
import BirthEntry from './screens/BirthEntry'
import ChartScreen from './screens/ChartScreen'
import LifeRiver from './screens/LifeRiver'
import PatternsDeck from './screens/PatternsDeck'
import OracleSession from './screens/OracleSession'

export default function App() {
  const { sessionId, hydrateFromServer, trustScore } = useStore()

  useEffect(() => {
    getSessionState(sessionId)
      .then(state => hydrateFromServer(state))
      .catch(() => {})
  }, [sessionId])

  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <div className="min-h-screen bg-deep-900 flex flex-col">
        <Nav />
        <TrustMeter score={trustScore} />
        <main className="flex-1 overflow-auto">
          <Routes>
            <Route path="/" element={<Navigate to="/birth" replace />} />
            <Route path="/birth" element={<BirthEntry />} />
            <Route path="/chart" element={<ChartScreen />} />
            <Route path="/river" element={<LifeRiver />} />
            <Route path="/patterns" element={<PatternsDeck />} />
            <Route path="/oracle" element={<OracleSession />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}
