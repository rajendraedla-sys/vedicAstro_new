# GEMINI.md — JyotishAI Project Guide

This file provides a comprehensive overview and instructional context for the JyotishAI project, an AI-powered Vedic astrology application based on the BV Raman tradition.

## Project Overview

**JyotishAI** is a sophisticated full-stack application that combines traditional Vedic astrology (Jyotish) with modern AI/ML techniques. Its core philosophy is a "zero-form" UX, where the AI observes a user's chart and provides findings through a conversational and confirmation-based interface.

### Key Features:
- **Intelligent Report Pipeline**: A 7-layer analysis engine that produces multi-domain life reports.
- **Reasoning Layer**: A dedicated astrological reasoning engine (`ChartReasoner`) that weights and ranks raw data before LLM processing.
- **Deep Matrix**: An ML system (XGBoost + SHAP) for pattern discovery and multi-year life forecasting.
- **Knowledge RAG**: Semantic search over 8,500+ astrological rules and 24,000+ text chunks from 180+ classical PDFs.
- **Real-time Oracle**: WebSocket-based streaming for interactive astrological guidance.
- **Precision Timing**: A 6-layer timing engine (Dasha × Transit intersection).

## Tech Stack

- **Frontend**: React 18, Vite, React Router, Zustand (state), Tailwind CSS, Framer Motion, D3.js (charting).
- **Backend**: FastAPI (Python 3.11+), AsyncPG (async PostgreSQL), Redis (caching), Qdrant (vector DB).
- **Astrology Engine**: PyJHora, Swiss Ephemeris (`pyswisseph`).
- **AI/ML**: OpenAI-compatible LLM integration (DeepSeek default), Sentence-Transformers (`all-MiniLM-L6-v2`), XGBoost, SHAP.
- **Data Pipeline**: LlamaIndex for RAG, HuggingFace Datasets for VedAstro integration.

## Development Environment & Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 16
- Redis
- Qdrant (Vector Database)

### Initial Setup
```bash
# 1. Install system services (PostgreSQL, Redis, Qdrant)
sudo bash setup-local.sh

# 2. Configure Database
make db-create

# 3. Install dependencies
make install
```

### Running the Application
```bash
# Start all local services (Postgres, Redis, Qdrant)
make start

# Start Backend + Frontend in parallel
make dev  # Runs backend on :8000 and frontend on :5000
```

### Knowledge Base Ingestion
Before running reports, you must ingest the rules and classical text chunks into Qdrant:
```bash
cd backend && python knowledge_ingest.py --rules   # Fast (~1 min)
cd backend && python knowledge_ingest.py --chunks  # Detailed (~5 min)
```

## Project Architecture & Conventions

### The Critical Reasoning Layer (`backend/chart_reasoning.py`)
This is the most important layer between raw data and LLM generation. **Do not send raw data dumps to the LLM.**
- **Weighted Power**: Planets are assigned "Effective Power" (0-100) based on Shadbala, Dignity, House position, Functional nature (Lagna-specific), and Dasha activation.
- **Functional Nature**: Uses `get_functional_nature(lagna, planet)` to determine if a natural benefic is a functional malefic (e.g., Jupiter for Libra Lagna).
- **Compression**: `ChartReasoner.compress_for_llm(topic)` produces a prioritized context string (14 sections) for the LLM.

### The Report Pipeline (`backend/horoscope_engine.py`)
1. **Compute**: `chart_service.py` returns raw planetary/house data.
2. **Reason**: `ChartReasoner` weights and ranks the findings.
3. **Assemble**: `ChapterAssembler` builds 20 base + 5 intelligent chapters.
4. **Intelligize**: `_build_report_intelligence()` adds Executive Summary, Life Theme, Action Plan, etc.
5. **Narrate**: `intelligent_narrative_generator.py` calls the LLM for Past/Present/Future sections.

### Backend API Conventions
- **Route Prefixes**: Some routes use `/api/` (Horoscope, Chat, Deep Matrix), others don't (Chart, Nadi, Analysis). Refer to `backend/main.py` for registration.
- **CORS**: Enabled for all origins (`*`) in development.
- **Database Access**: Use `fetch_one`, `fetch_all`, `execute` from `database.py`.

### Frontend Conventions
- **State Management**: Zustand store is persisted in `localStorage`.
- **API Base**: `api.js` uses an empty `baseURL`, relying on Vite proxy in `vite.config.js`.
- **Styling**: Tailwind CSS with Framer Motion for animations.

## Key Development Commands

| Command | Description |
|---------|-------------|
| `make test` | Runs all backend and frontend tests |
| `make db-shell` | Opens PostgreSQL shell for the project |
| `make status` | Checks health of Postgres, Redis, and Qdrant |
| `pytest tests/test_intelligent_horoscope_e2e.py` | Runs E2E report generation tests |
| `python backend/knowledge_ingest.py --stats` | Shows Qdrant collection statistics |

## Environment Variables (.env)

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `LLM_PROVIDER` | `deepseek` (default), `local`, or `openai` |
| `DEEPSEEK_API_KEY` | Required for DeepSeek integration |
| `REDIS_URL` | Redis connection URL |
| `QDRANT_HOST` / `PORT` | Connection details for Qdrant |
| `FEATURE_STREAMING` | Boolean to enable/disable WebSocket streaming |

## Core Directories

- `backend/`: Core FastAPI application and astrology logic.
- `frontend/`: React + Vite frontend application.
- `api/routes/`: Modularized API endpoints.
- `agents/`: LLM agent logic and prompts.
- `astropdfdb/`: Source PDFs for the Knowledge Base.
- `backend/deep_matrix/`: ML system for pattern discovery.
- `extracted_rules/`: JSON rules extracted from classical texts.
