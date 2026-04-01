import { create } from 'zustand'
import { persist } from 'zustand/middleware'

const generateSessionId = () => `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`

export const useStore = create(
  persist(
    (set, get) => ({
      sessionId: generateSessionId(),
      trustScore: 0,
      hasChart: false,
      chartDigest: null,
      svg: null,
      birthData: null,
      observableProfile: null,
      eventsCount: 0,
      patternsCount: 0,
      predictions: [],
      currentScreen: 'birth',
      isLoading: false,
      streamingText: '',
      isStreaming: false,

      setTrustScore: (score) => set({ trustScore: score }),
      setChart: (chartDigest, svg) => set({ chartDigest, svg, hasChart: true }),
      setBirthData: (birthData) => set({ birthData }),
      setObservableProfile: (profile) => set({ observableProfile: profile }),
      setCurrentScreen: (screen) => set({ currentScreen: screen }),
      setLoading: (isLoading) => set({ isLoading }),
      setStreamingText: (text) => set({ streamingText: text }),
      setIsStreaming: (isStreaming) => set({ isStreaming }),
      addPrediction: (pred) => set((s) => ({ predictions: [pred, ...s.predictions] })),
      setPredictions: (predictions) => set({ predictions }),
      incrementEvents: () => set((s) => ({ eventsCount: s.eventsCount + 1 })),
      incrementPatterns: () => set((s) => ({ patternsCount: s.patternsCount + 1 })),

      resetSession: () => set({
        sessionId: generateSessionId(),
        trustScore: 0,
        hasChart: false,
        chartDigest: null,
        svg: null,
        birthData: null,
        observableProfile: null,
        eventsCount: 0,
        patternsCount: 0,
        predictions: [],
        currentScreen: 'birth'
      }),

      hydrateFromServer: (state) => set({
        trustScore: state.trust_score || 0,
        hasChart: state.has_chart || false,
        chartDigest: state.chart_digest || null,
        svg: state.svg || null,
        birthData: state.birth_data || null,
        observableProfile: state.observable_profile || null,
        eventsCount: state.events_count || 0,
        patternsCount: state.patterns_count || 0
      })
    }),
    {
      name: 'jyotishai-store',
      partialize: (state) => ({
        sessionId: state.sessionId,
        trustScore: state.trustScore,
        hasChart: state.hasChart,
        chartDigest: state.chartDigest,
        svg: state.svg,
        birthData: state.birthData,
        currentScreen: state.currentScreen
      })
    }
  )
)
