# App Restructure: Auth Gate + Expert Oracle Chat + Nav Cleanup

## Context

Three architectural changes:
1. **Auth as landing page** — `/auth` is the gate. New users → email first → `/birth`. Returning users → see saved charts. (DONE in previous session, just needs route change)
2. **Remove Forecast + Feedback tabs** — these are not needed as standalone screens. Forecast data feeds into Oracle chat; feedback is collected inline via ResearchValidation.
3. **Oracle = Expert Astrologer Chat** — full tool access to ALL backend engines. LLM decides which tool to call based on user question. This is THE primary interaction after chart computation.

Previous session completed:
- Stale cache fix (setChart clears derived state) ✓
- Auth screen with email login + max 5 charts ✓
- Edit/Recompute buttons on ChartScreen ✓
- BirthEntry pre-fill from existing birthData ✓
- Backend /auth/session/{id}/load and DELETE endpoints ✓

## Change 1: Auth as Landing Page + Nav Cleanup

### Route Changes (`App.jsx`)
- `/` → redirects to `/auth` (was `/home`)
- `/auth` — landing page: email login → saved charts → new chart
- Remove `/forecast` route (data feeds into Oracle)
- Remove `/feedback` route (feedback collected inline via ResearchValidation)
- `/oracle` → rename to `/chat` (primary interaction screen)

### Nav (`Nav.jsx`) — 4 tabs:
```
My Charts (/auth) | Chart (/chart) | Reports (/reports) | Oracle (/chat)
```
Remove: Home, Forecast, Feedback. Oracle unlocked when hasChart=true.

### Smart Redirect (`App.jsx`)
```javascript
<Route path="/" element={
  useStore.getState().userEmail
    ? <Navigate to="/auth" />  // returning user → show saved charts
    : <Navigate to="/auth" />  // new user → email first
} />
```

## Change 2: Expert Oracle Chat — Full Tool Access

### Architecture
```
User types question
    ↓
POST /api/chat  (or WebSocket /ws/chat)
    ↓
UnifiedChatOrchestrator.process_message()
    ↓
1. Classify intent (PREDICTION, TIMING, RESEARCH, COMPARISON, etc.)
2. Extract topic (career, marriage, health, children, etc.)
3. Call tools based on intent:
    ↓
┌─────────────────────────────────────────────────────────┐
│  TOOL LAYER — LLM decides which to call                  │
│                                                           │
│  analyze_vedic_research()     → 14Q profiling results    │
│  compress_chart_for_analysis()→ 5-signal chart summary   │
│  search_astrological_rules()  → RAG: classical texts     │
│  get_dasha_timeline()         → 120-year period table    │
│  rate_dasha_period_7layer()   → star rating per period   │
│  get_rule_performance()       → feedback accuracy stats  │
│  get_btr_probes()            → rectification questions   │
│  search_chunks()             → long-form text passages   │
│                                                           │
│  + Session memory: past messages, confirmed events,       │
│    key findings, topics discussed, trust score            │
└─────────────────────────────────────────────────────────┘
    ↓
4. Build unified prompt with tool results + session context
5. Stream LLM response
6. Update session memory with findings
7. Return suggestions for follow-up
```

### Backend: Enhanced `unified_chat.py`

The orchestrator already has `gather_data_parallel()` which runs 6 async tasks. Enhance to:

1. **Auto-load context at session start**: When chart is loaded into session, automatically run:
   - `VedicResearchEngine.analyze_all()` → cache as `session.research_findings`
   - `ChartReasoner.compress_for_llm('general')` → cache as `session.chart_summary`
   - `get_full_dasha_table()` → cache as `session.dasha_table`
   This way every message has rich context without tool calls.

2. **On-demand tool calls**: Based on intent, call specific tools:
   - PREDICTION → `compress_for_llm(topic)` + `rate_dasha_period_7layer()` for relevant periods
   - TIMING → `get_dasha_timeline()` + find best windows for topic
   - RESEARCH → `search_astrological_rules(query)` + `search_chunks(query)`
   - COMPARISON → load second chart + compare
   - FEEDBACK → `get_rule_performance()` + show accuracy stats

3. **System prompt**: Expert astrologer persona with:
   - Full chart context (pre-loaded)
   - Research findings (14 questions with timing)
   - Active dasha period with 7-layer rating
   - Session history (past messages + confirmed events)
   - Classical text citations from RAG
   - Feedback accuracy data (which rules are proven)

4. **Confirmed events feed back**: When user says "Yes I got married in 2008", chat records this as confirmed event → feeds into BTR + feedback analysis agent.

### Frontend: Redesigned Oracle/Chat Screen

Replace current OracleSession.jsx with a modern chat interface:

- **Auto-context panel** (top): Shows loaded chart summary, current dasha, research highlights
- **Chat messages**: User messages + AI responses with citations
- **Tool usage indicators**: When AI calls a tool, show "Searching classical texts..." or "Analyzing dasha periods..."
- **Inline confirmations**: When AI makes a prediction, show Yes/Partly/No buttons
- **Suggestion chips**: Follow-up questions the AI suggests
- **No trust gate**: Remove the 65-point trust requirement. Chat is the primary interaction.

### Data Flow: Chart JSON → Chat Session → LLM

```
BirthEntry computes chart → store.chartDigest
    ↓
User opens /chat → createChatSession(userSessionId)
    ↓
Backend loads chart into ConversationMemory:
  - chart_data: full planet positions, houses, dignities
  - research_findings: 14Q analysis (pre-computed)
  - dasha_table: 120-year timeline (pre-computed)
  - chart_summary: compressed 5-signal text
    ↓
User asks: "When will I get married?"
    ↓
Intent: TIMING, Topic: marriage
    ↓
Tools called:
  1. compress_chart_for_analysis('marriage') → 7th house, Venus, DK analysis
  2. rate_dasha_period_7layer() for upcoming marriage-relevant periods
  3. search_astrological_rules('7th lord marriage timing') → classical rules
    ↓
LLM receives:
  - System: "You are P.V.R. Narasimha Rao, expert Vedic astrologer..."
  - Context: chart summary + research findings + dasha timeline
  - Tool results: marriage analysis + timing windows + classical citations
  - History: previous messages in this session
    ↓
LLM streams: "Your 7th lord Venus is in Leo (H11), D9 exalted — strong marriage
  indicator. Venus-Saturn AD (2026-2029) is the strongest window at ★★★★☆.
  Classical reference: BPHS 27.3 states..."
    ↓
Follow-up suggestions: ["What about partner profession?", "Show me children timing"]
```

### Feedback Integration in Chat

When user confirms/denies a chat prediction:
1. Chat records as confirmed_event in session memory
2. Backend saves to `prediction_feedback` table
3. Research validation answers fed to observable_profile
4. Feedback analysis agent processes during next cycle
5. Rule accuracy weights updated → future predictions more accurate

## Files to Modify

| File | Change |
|------|--------|
| `frontend/src/App.jsx` | `/` → `/auth`. Remove forecast/feedback routes. `/oracle` → `/chat` |
| `frontend/src/components/Nav.jsx` | 4 tabs: My Charts, Chart, Reports, Oracle |
| `frontend/src/screens/OracleSession.jsx` | Rewrite as modern chat with tool indicators |
| `backend/unified_chat.py` | Auto-load research+dasha at session start. Add tool routing by intent |
| `backend/main.py` | Enhance `/api/chat` to pass tool results. Add `/api/chat/session/{id}/preload` |
| `frontend/src/lib/api.js` | Update chat API calls |

## Implementation Order
1. **Nav + route cleanup** — remove forecast/feedback, rename oracle→chat, auth as landing (quick)
2. **Backend chat enhancement** — auto-preload context, add tool routing in unified_chat.py
3. **Frontend chat redesign** — modern chat UI with tool indicators + inline confirmations
4. **Feedback loop in chat** — confirmed events → prediction_feedback → learning

## Verification
1. Open app → lands on `/auth` (email screen)
2. Enter email → see saved charts → click one → `/chart` loads
3. Click Oracle tab → `/chat` opens with pre-loaded context
4. Ask "When will I get married?" → AI uses chart reasoning + dasha timeline + RAG
5. AI shows timing with ★ ratings + classical citations
6. User confirms "Yes I got married in 2008" → event saved to feedback
7. Next question uses accumulated context from previous answers
8. Check Nav has 4 tabs only: My Charts | Chart | Reports | Oracle
