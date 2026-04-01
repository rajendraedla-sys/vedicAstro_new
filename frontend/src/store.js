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
      lifeReport: null,
      btrResult: null,
      isRectified: false,
      researchFindings: null,
      userEmail: null,
      savedCharts: [],
      chatSessionId: null,
      chatMessages: [],
      currentScreen: 'birth',
      isLoading: false,
      streamingText: '',
      isStreaming: false,

      setTrustScore: (score) => set({ trustScore: score }),

      // FIX: Clear ALL derived state when chart changes
      setChart: (chartDigest, svg) => set({
        chartDigest, svg, hasChart: true,
        researchFindings: null,
        lifeReport: null,
        btrResult: null,
        isRectified: false,
        chatSessionId: null,
        chatMessages: [],
      }),

      setBirthData: (birthData) => set({ birthData }),
      setBTRResult: (btrResult) => set({ btrResult, isRectified: !!btrResult }),
      setResearchFindings: (findings) => set({ researchFindings: findings }),

      // FIX: Also clear researchFindings on rectification
      applyRectification: (rectifiedTime, newChart) => set((s) => ({
        chartDigest: newChart || s.chartDigest,
        birthData: s.birthData ? { ...s.birthData, tob: rectifiedTime, tob_original: s.birthData.tob } : s.birthData,
        lifeReport: null,
        researchFindings: null,
        isRectified: true,
      })),

      setObservableProfile: (profile) => set({ observableProfile: profile }),
      setCurrentScreen: (screen) => set({ currentScreen: screen }),
      setLoading: (isLoading) => set({ isLoading }),
      setStreamingText: (text) => set({ streamingText: text }),
      setIsStreaming: (isStreaming) => set({ isStreaming }),
      addPrediction: (pred) => set((s) => ({ predictions: [pred, ...s.predictions] })),
      setPredictions: (predictions) => set({ predictions }),
      setLifeReport: (lifeReport) => set({ lifeReport }),
      incrementEvents: () => set((s) => ({ eventsCount: s.eventsCount + 1 })),
      incrementPatterns: () => set((s) => ({ patternsCount: s.patternsCount + 1 })),

      // Auth
      setUserEmail: (email) => set({ userEmail: email }),
      setSavedCharts: (charts) => set({ savedCharts: charts }),

      // Chat session persistence
      setChatSession: (id, messages) => set({ chatSessionId: id, chatMessages: messages || [] }),
      addChatMessage: (msg) => set((s) => ({ chatMessages: [...s.chatMessages, msg] })),

      // Load a saved chart session
      loadSavedChart: (chartData) => set({
        sessionId: chartData.session_id,
        chartDigest: chartData.chart_digest,
        svg: chartData.svg || null,
        birthData: chartData.birth_data || null,
        hasChart: !!chartData.chart_digest,
        // Clear derived state for fresh analysis
        researchFindings: null,
        lifeReport: null,
        btrResult: null,
        isRectified: false,
        currentScreen: 'chart',
      }),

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
        lifeReport: null,
        btrResult: null,
        isRectified: false,
        researchFindings: null,
        chatSessionId: null,
        chatMessages: [],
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
        lifeReport: state.lifeReport,
        btrResult: state.btrResult,
        isRectified: state.isRectified,
        researchFindings: state.researchFindings,
        userEmail: state.userEmail,
        chatSessionId: state.chatSessionId,
        chatMessages: state.chatMessages,
        currentScreen: state.currentScreen
      })
    }
  )
)
