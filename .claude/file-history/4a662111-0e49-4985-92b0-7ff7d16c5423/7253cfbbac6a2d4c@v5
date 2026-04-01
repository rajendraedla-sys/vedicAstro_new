# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

JyotishAI is an AI-powered Vedic astrology application built on the BV Raman tradition. Core UX philosophy: the user never fills a form — the AI observes their chart and declares what it sees. Data is collected through confirmation, not input.

## Development Commands

### Frontend (React + Vite)
```bash
cd frontend && npm install   # Install dependencies
cd frontend && npm run dev   # Dev server on port 5000
cd frontend && npm run build # Production build
```

### Backend (FastAPI + Python)
```bash
cd backend && PYTHONPATH=/home/ubunutu python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
`PYTHONPATH` must include project root — `main.py` does `from backend.deep_matrix import ...`.

### Full Stack
```bash
bash start.sh  # Runs backend (port 8000) + frontend (port 5000) in parallel
```

### Local Services Setup
```bash
sudo bash setup-local.sh  # One-time: installs PostgreSQL, Redis, Qdrant locally
make start                 # Start all local services (postgres, redis, qdrant)
make stop                  # Stop all local services
make status                # Check service health
```

### Knowledge Base Ingestion
```bash
cd backend && python knowledge_ingest.py          # Full ingest (8,572 rules + 23,986 chunks → Qdrant)
cd backend && python knowledge_ingest.py --rules   # Rules only (~65s)
cd backend && python knowledge_ingest.py --chunks  # PDF chunks only (~5min)
cd backend && python knowledge_ingest.py --stats   # Show Qdrant collection stats
```

### Makefile Commands
```bash
make setup       # Run setup-local.sh (requires sudo)
make install     # Install Python + Node dependencies
make start       # Start local services (PostgreSQL, Redis, Qdrant)
make stop        # Stop local services
make status      # Check service status
make dev         # Run backend + frontend together
make backend     # Run backend only (port 8000)
make frontend    # Run frontend only (port 5000)
make db-shell    # PostgreSQL shell
make db-backup   # Backup database
make test        # Run all tests
make test-e2e    # Run E2E tests
```

### Tests
```bash
pytest tests/ -v                                    # All tests
pytest tests/test_phase1.py -v                      # Single phase test
pytest tests/test_intelligent_horoscope_e2e.py -v   # E2E tests
pytest tests/test_phase1.py::TestNavamsa -v         # Single test class
```

## Architecture

### Tech Stack
- **Frontend**: React 18 + Vite + React Router + Zustand (state) + Tailwind CSS + Framer Motion + D3
- **Backend**: FastAPI (Python 3.11+) with async PostgreSQL (AsyncPG)
- **Chart Engine**: PyJHora + Swiss Ephemeris (`swisseph`) for Vedic astrology computation
- **LLM**: OpenAI-compatible client — DeepSeek (default), local LLM, OpenAI — via `LLM_PROVIDER` env var
- **RAG**: Qdrant vector DB with sentence-transformers (`all-MiniLM-L6-v2`, 384-dim)
- **ML Pipeline**: XGBoost + SHAP for pattern discovery (Deep Matrix system)
- **Real-time**: FastAPI WebSocket for oracle streaming
- **Local services**: PostgreSQL, Redis, Qdrant — all local, no Docker

### The Report Pipeline (Critical Path)

This is the most important data flow in the system. Every horoscope report goes through these layers:

```
chart_service.py::compute_chart()
    Returns: planets, houses, shadbala (simplified: {planet: float}),
             ashtakavarga (per-planet: {planet: {house_N: int}}), active_dasha
                    ↓
chart_reasoning.py::ChartReasoner(chart_digest)
    Computes: planet effective power (0-100 composite score),
              functional nature per lagna, neecha bhanga, combustion,
              event mapping, peak timing windows, transit forecast
    Output:   compress_for_llm(topic) → 14-section weighted context string
                    ↓
horoscope_engine.py::generate_intelligent_report()
    Orchestrates: LifeContext → DashaMapper → NameCorrelation → TattvaHealth
    Generates:    20 base chapters + 5 intelligent chapters (via ChapterAssembler)
    Post-process: _build_report_intelligence() adds executive summary,
                  life theme, action plan, risk assessment, remedies, yogas
                    ↓
intelligent_narrative_generator.py::_generate_computed_findings()
    Calls ChartReasoner.compress_for_llm(topic) — this is THE bottleneck
    LLM receives 14 prioritized sections, not raw data dumps
                    ↓
LLM (DeepSeek) generates Past / Present / Future sections per chapter
                    ↓
Frontend (ChartScreen.jsx) renders:
    Executive Summary → Life Theme → Personality → Dasha Timeline →
    Saturn Alerts → Yogas → Risks → Action Plan → Remedies → Chapters
```

### chart_reasoning.py — The Reasoning Layer

This file sits between raw computation and LLM. It prevents the LLM from receiving unweighted/unranked data.

**`compute_planet_effective_power(chart)`** — Weighted composite score per planet (0-100):
- Shadbala (0-20pts) — handles both simplified (`{"Sun": 100.0}`) and detailed (`{"Sun": {"total_rupas": 7.5}}`) formats
- Dignity (0-15pts) — exalted/debilitated/own sign, with neecha bhanga check
- House position (0-10pts) — kendra/trikona/dusthana
- Functional nature (0-15pts) — per-lagna yogakaraka/benefic/malefic (NOT natural benefic/malefic)
- Dasha activation (0-15pts) — current MD/AD lord gets bonus
- Combustion penalty — cazimi (bonus), combust (penalty), deeply combust (severe penalty)
- MKS penalty — Marana Karaka Sthana detection

**`get_functional_nature(lagna, planet)`** — Returns "YOGAKARAKA (4+5 lord)" for Saturn-Libra, "malefic (3+6 lord)" for Jupiter-Libra, etc. This is the most important astrological correction — natural benefics can be functional malefics.

**`ChartReasoner.compress_for_llm(topic)`** — Produces 14-section string:
1. DOMINANT PLANETS (top 3 with scores)
2. HOUSE STRENGTH (ashtakavarga bindus for topic house)
3. FUNCTIONAL ROLES (all planets for this lagna)
4. SPECIAL CONDITIONS (combustion, neecha bhanga, MKS, retrograde)
5. LIKELY LIFE EVENTS (from EVENT_MAP ontology, ranked by probability)
6. TIMING ASSESSMENT (peak windows)
7. CURRENT TRANSITS (Swiss Ephemeris, with future sign-change dates)
8. RETROGRADE STATUS
9. NAKSHATRA INTERPRETATION
10. RAHU-KETU KARMIC AXIS
11. PARIVARTANA (mutual exchange) YOGAS
12. DIVISIONAL CHART (D9 for marriage, D10 for career)
13. THREE-LEVEL DASHA CONNECTION (MD+AD+PAD to topic houses)
14. DASHA-TRANSIT CONVERGENCE (when dasha and transit align)

**`EVENT_MAP`** — Ontology mapping chart patterns to real-life events:
```python
("Saturn", "10th") → ["slow_steady_rise", "manufacturing_infrastructure", "structured_corporate_career"]
("Venus", "7th")   → ["love_marriage", "attractive_spouse", "romantic_life"]
("10th_lord", "dusthana") → ["career_struggles", "job_dissatisfaction"]
```

### Shadbala/Ashtakavarga Format Handling

`chart_service.py` returns simplified formats. `chart_reasoning.py` handles both:

| Data | From chart_service | ChartReasoner handles |
|------|-------------------|----------------------|
| Shadbala | `{"Sun": 100.0, "Moon": 160.0}` (60=debilitated, 100=neutral, 160=exalted) | Converts to rupas: value/20 → 3-8 range |
| Ashtakavarga | `{"Sun": {"house_1": 4, "house_2": 6, ...}}` (per-planet BAV) | Sums per-planet to compute SAV per house |

### Report Intelligence Layer (`_build_report_intelligence()`)

Runs ONCE after all chapters. Adds these fields to the report:

| Field | Source | Content |
|-------|--------|---------|
| `executive_summary` | LLM call with compressed context | 1 paragraph: life direction, #1 opportunity, #1 risk, action to take |
| `life_theme` | ChartReasoner dominant planets | Career archetype, dominant planets with scores, strongest/weakest houses |
| `personality_profile` | Dominant planet mapping | Style, decision-making, risk tolerance, lagna nature |
| `dasha_timeline` | DashaLifeMapper (already has ISO dates) | MD/AD/PAD with calendar dates (YYYY-MM-DD) |
| `specific_remedies` | PLANET_REMEDIES dict + weakness ranking | Gemstone, mantra, fasting, charity per weak planet |
| `graded_yogas` | Yoga list + planet power scores | POTENT/ACTIVE/NOMINAL grading per yoga |
| `risk_assessment` | Planet powers + combustion + Sade-Sati | Top 5 risks ranked by severity |
| `action_plan` | Dasha periods + life context | 3 quarterly actions with dasha, focus, risk level |
| `saturn_transit_warning` | gochara.compute_sade_sati() | Only present when Sade-Sati or Small Panoti is active |
| `dasha_transition_alerts` | Dasha remaining time check | Alert when AD/PAD changes within 30/90 days |
| `contradictions_resolved` | Planet power hierarchy | Resolution using yogakaraka > exalted > higher shadbala |
| `suppress_base_chapters` | Topic overlap detection | Which base chapters to hide when intelligent chapter covers same topic |
| `report_confidence` | Chapter confidence averaging | Overall confidence score |

### RAG & Knowledge Pipeline

```
186 PDFs (astropdfdb/)
    ↓
knowledge_ingest.py → Merges 6 sources, deduplicates by content hash,
                       generates embeddings, uploads to Qdrant
    ↓
Qdrant collections:
  jyotish_rules  (8,572 vectors)  ← Unified rules from all sources
  jyotish_chunks (23,986 vectors) ← PDF text chunks from 186 classical texts
    ↓
qdrant_rag.py (QdrantRAG singleton)
  search_rules() → semantic search with metadata filters (planet, house, domain, type)
  search_chunks() → semantic search over raw PDF text
  build_chart_context() → enriched context for agents
    ↓
Feeds into:
  knowledge_base.py::build_chart_context_for_agent() → appends Qdrant results for all 9 agents
  rule_retriever.py::get_rules_for_chart() → merges keyword + Qdrant semantic results
  rule_retriever.py::search_rules() → hybrid keyword + Qdrant search
```

### LLM Provider Priority (`backend/openai_client.py`)
1. `AI_INTEGRATIONS_*` env vars (Replit) — always wins if set
2. DeepSeek API (default `LLM_PROVIDER=deepseek`)
3. Local LLM server (`LLM_PROVIDER=local`)
4. OpenAI API (`LLM_PROVIDER=openai`)

### Backend API Route Structure

Routes have **mixed prefixes** — some include `/api/`, some don't:

| Prefix | Examples | Has `/api/`? |
|--------|----------|-------------|
| Chart | `/chart/compute`, `/chart/{id}` | No |
| Session | `/session/{id}/state` | No |
| Nadi | `/nadi/session/start`, `/nadi/session/event` | No |
| Predictions | `/predictions/list`, `/predictions/generate` | No |
| Analysis | `/analysis/indicators/{id}`, `/analysis/probes/{id}` | No |
| Horoscope | `/api/horoscope/report`, `/api/horoscope/report/intelligent/v2` | Yes |
| Feedback | `/api/intelligent-feedback/session/{id}` | Yes |
| Chat | `/api/chat`, `/api/chat/session` | Yes |
| Deep Matrix | `/api/deep-matrix/status` | Yes |
| WebSocket | `/ws/session/stream`, `/ws/chat` | No (uses `/ws/`) |

The Vite proxy in `frontend/vite.config.js` forwards all these prefixes to `localhost:8000` **without rewriting**. Frontend `api.js` uses `baseURL = ''` (empty).

### Frontend Report Display (`ChartScreen.jsx`)

After the report API returns, ChartScreen renders (in order):
1. Format indicator badge
2. Life Context (age, gender, stage, focus areas)
3. Current Dasha Period (MD/AD/PAD grid)
4. Event Timing Analysis (marriage/career/children predictions)
5. Report Meta (lagna, moon, sun, nakshatra)
6. **Executive Summary** (gradient card)
7. **Life Theme** (career archetype + dominant planets)
8. **Personality Profile** (style, decisions, risk)
9. **Dasha Timeline** (calendar dates with yogakaraka badge)
10. **Saturn Transit Warning** (Sade-Sati alert, red)
11. **Dasha Transition Alerts** (upcoming changes, orange)
12. **Graded Yogas** (POTENT/ACTIVE/NOMINAL pills)
13. **Risk Assessment** (HIGH/MODERATE severity)
14. **Action Plan** (quarterly cards with focus + risk level)
15. **Specific Remedies** (gemstone, mantra, fasting, charity)
16. Chapters (intelligent with Past/Present/Future, or base with markdown)

### Key Patterns
- `chart_reasoning.py::ChartReasoner` is the critical reasoning layer — all strength data flows through it
- `intelligent_narrative_generator.py::_generate_computed_findings()` calls `ChartReasoner.compress_for_llm()` as its primary data source
- `_build_report_intelligence()` in `horoscope_engine.py` runs ONCE as post-processing
- `_rules_conflict()` / `_resolve_conflict()` use planet power hierarchy, not just confidence scores
- All agents get Qdrant-enriched context via `build_chart_context_for_agent()`
- WebSocket uses JSON with `type` field for multiplexing
- Zustand store persists to localStorage under `jyotishai-store` key

### Deep Matrix ML System (`backend/deep_matrix/`)
5-phase pipeline extracting 2,583 features from natal charts:
1. Feature extraction (20+ modules including combustion, retrograde, strength composites)
2. Outcome data collection (`event_service.py`, `event_api.py`)
3. Pattern discovery via XGBoost + SHAP (`pattern_discovery.py`)
4. 10-year prediction generation (`prediction_generator.py`)
5. Continuous learning with feedback loop (`continuous_learning.py`, `train_models.py`)

## Database Schema (PostgreSQL)
8 tables: `users`, `birth_data`, `observable_profiles`, `predictions`, `trust_scores`, `timeline_events`, `pattern_responses`, `family_charts`

## Environment Variables

See `.env.example` for full list. Key variables:
```
DATABASE_URL=postgresql://jyotishai:jyotishai_local_dev@localhost:5432/jyotishai
LLM_PROVIDER=deepseek              # deepseek (default), local, openai, mock
DEEPSEEK_API_KEY=sk-...            # DeepSeek API key
REDIS_URL=redis://localhost:6379/0
QDRANT_HOST=localhost
QDRANT_PORT=6333
TAVILY_API_KEY=tvly-...            # Web search for research agent
FEATURE_*                          # Feature flags (STREAMING, WEB_SEARCH, DASHA, YOGA, etc.)
```
