# JyotishAI: Gap Analysis & Phased Build Plan

**Blueprint vs Current Implementation Analysis**

Generated: 2026-03-23

---

## Executive Summary

The master blueprint defines a comprehensive 9-agent mesh with 10-state session machine, 6-layer timing engine, dual-vector Nadi search, and 5 self-healing loops. The current implementation is approximately **35-40% complete** with foundational elements in place but missing critical architectural components.

**Current State:**
- Basic natal chart computation (D-1 only)
- Vimsottari Dasha (single dasha system)
- 8 agent functions (not orchestrated via LangGraph)
- Simple trust scoring
- WebSocket streaming
- 5-screen UX shell

**Missing Critical Elements:**
- LangGraph state machine orchestration
- LAGNA_VERIFY blocker state
- Navamsa (D-9) and other divisional charts
- 6-layer timing engine
- Nadi dual-vector search
- Self-healing loops

---

## Part 1: Gap Summary Tables

### 1.1 Architecture Gaps

| Blueprint Requirement | Current Status | Gap Severity |
|----------------------|----------------|--------------|
| 12-Step Unified Flow | Partial (6 of 12) | CRITICAL |
| 9-Agent Mesh | 8 functions, no orchestration | CRITICAL |
| 10-State Session Machine | No state machine | CRITICAL |
| LangGraph StateGraph | Not implemented | CRITICAL |
| LAGNA_VERIFY blocker state | Not implemented | CRITICAL |
| ChartDigestFilter per agent | Not implemented | HIGH |
| Source reliability multiplier | Stored but not applied | HIGH |

### 1.2 Chart Computation Gaps

| Computation | Blueprint | Current | Gap |
|-------------|-----------|---------|-----|
| Navamsa (D-9) | Required | NOT IMPLEMENTED | CRITICAL |
| Gochara from Moon | Required | NOT IMPLEMENTED | CRITICAL |
| Tajaka annual chart | Required | NOT IMPLEMENTED | CRITICAL |
| Special Lagnas (AL, HL, GL) | Required | NOT IMPLEMENTED | HIGH |
| Jaimini Karakas | Required | NOT IMPLEMENTED | HIGH |
| Full Shadbala | Required | Stub only | HIGH |
| 300+ Yogas | Required | 12 yogas only | HIGH |

### 1.3 Agent System Gaps

| Agent | Blueprint Role | Current | Gap |
|-------|---------------|---------|-----|
| Agent 0 | Nadi Orchestrator (LangGraph) | NOT IMPLEMENTED | CRITICAL |
| Agent 5 | Pattern Matching (pgvector) | NOT IMPLEMENTED | CRITICAL |
| Agent 6 | Research (RAG + Tavily) | NOT IMPLEMENTED | HIGH |
| Agent 7 | 6-Layer Timing | NOT IMPLEMENTED | CRITICAL |
| Agent 9 | Self-Healing (Celery) | NOT IMPLEMENTED | HIGH |

---

## Part 2: Phased Build Plan with Tasks

---

## PHASE 0: Foundation Fixes
**Duration:** 2 Weeks
**Goal:** Fix critical architectural gaps before adding features

### Task 0.1: Install pgvector & Create Embedding Schema
**Duration:** 2 days

**Implementation:**
```sql
-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Chart embeddings table (512 dimensions)
CREATE TABLE chart_embeddings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    embedding vector(512) NOT NULL,
    chart_hash VARCHAR(64) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, chart_hash)
);

-- Life profile embeddings table (256 dimensions)
CREATE TABLE life_embeddings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    embedding vector(256) NOT NULL,
    profile_version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for similarity search
CREATE INDEX idx_chart_embedding ON chart_embeddings
    USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
CREATE INDEX idx_life_embedding ON life_embeddings
    USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Yoga weights table for self-healing
CREATE TABLE yoga_weights (
    id SERIAL PRIMARY KEY,
    yoga_name VARCHAR(100) UNIQUE NOT NULL,
    base_weight FLOAT DEFAULT 1.0,
    current_weight FLOAT DEFAULT 1.0,
    hit_count INTEGER DEFAULT 0,
    miss_count INTEGER DEFAULT 0,
    last_calibrated TIMESTAMP,
    flagged_for_review BOOLEAN DEFAULT FALSE
);

-- Question hit rates for optimization
CREATE TABLE question_hit_rates (
    id SERIAL PRIMARY KEY,
    question_id VARCHAR(100) UNIQUE NOT NULL,
    question_text TEXT NOT NULL,
    domain VARCHAR(50),
    total_responses INTEGER DEFAULT 0,
    confirmed_count INTEGER DEFAULT 0,
    hit_rate FLOAT DEFAULT 0.0,
    rank_order INTEGER DEFAULT 100,
    is_active BOOLEAN DEFAULT TRUE,
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**Deliverables:**
- [ ] pgvector extension installed
- [ ] chart_embeddings table created with index
- [ ] life_embeddings table created with index
- [ ] yoga_weights table created
- [ ] question_hit_rates table created

---

### Task 0.2: Implement ChartDigestFilter Class
**Duration:** 2 days

**Implementation:**
```python
# backend/chart_digest_filter.py

from typing import Dict, List, Any, Optional
import re

class ChartDigestFilter:
    """
    Filter ChartDigest to role-specific views per agent.
    Prevents context overflow and focuses each agent on relevant data.
    """

    AGENT_VIEWS = {
        "lagna_verify": [
            "lagna", "lagna_degree", "lagna_nakshatra", "lagna_pada",
            "planets.Moon", "planets.Sun", "planets.Mars",
            "ayanamsha", "reliability_score", "reliability_source"
        ],
        "socratic": [
            "lagna", "lagna_nakshatra", "house_lords",
            "planets", "active_dasha", "yogas",
            "nakshatra", "nakshatra_pada"
        ],
        "observatory": [
            "lagna", "planets", "house_lords", "active_dasha",
            "yogas", "karakas"
        ],
        "rectification": [
            "lagna", "lagna_degree", "planets.Moon",
            "active_dasha", "kp_sublords", "nakshatra"
        ],
        "research": [
            "yogas[0:1]", "lagna", "active_dasha"
        ],
        "timing": [
            "active_dasha", "gochara_from_moon", "ashtakavarga",
            "tajaka_annual", "shadbala", "planets",
            "d9_positions", "special_lagnas"
        ],
        "prediction": [
            "yogas[0:10]", "house_lords", "karakas", "active_dasha",
            "special_lagnas", "d9_positions", "kp_sublords",
            "planets", "lagna", "reliability_score"
        ],
        "embedding": [
            "all"
        ]
    }

    @classmethod
    def filter(cls, chart_digest: Dict[str, Any], agent_role: str) -> Dict[str, Any]:
        """
        Filter chart_digest to only include fields relevant for the agent.

        Args:
            chart_digest: Full chart data
            agent_role: One of the AGENT_VIEWS keys

        Returns:
            Filtered chart_digest with only relevant fields
        """
        if agent_role not in cls.AGENT_VIEWS:
            return chart_digest

        fields = cls.AGENT_VIEWS[agent_role]

        if "all" in fields:
            return chart_digest

        filtered = {}

        for field in fields:
            value = cls._extract_field(chart_digest, field)
            if value is not None:
                cls._set_nested(filtered, field, value)

        return filtered

    @classmethod
    def _extract_field(cls, data: Dict, field: str) -> Any:
        """Extract a field, handling nested paths and array slices."""

        # Handle array slicing: "yogas[0:10]"
        slice_match = re.match(r'(\w+)\[(\d+):(\d+)\]', field)
        if slice_match:
            name, start, end = slice_match.groups()
            if name in data and isinstance(data[name], list):
                return data[name][int(start):int(end)]
            return None

        # Handle nested paths: "planets.Moon"
        if '.' in field:
            parts = field.split('.')
            current = data
            for part in parts:
                if isinstance(current, dict) and part in current:
                    current = current[part]
                else:
                    return None
            return current

        # Simple field
        return data.get(field)

    @classmethod
    def _set_nested(cls, data: Dict, field: str, value: Any) -> None:
        """Set a value in nested dict structure."""

        # Handle array slicing - just use the base name
        slice_match = re.match(r'(\w+)\[\d+:\d+\]', field)
        if slice_match:
            data[slice_match.group(1)] = value
            return

        # Handle nested paths
        if '.' in field:
            parts = field.split('.')
            current = data
            for part in parts[:-1]:
                if part not in current:
                    current[part] = {}
                current = current[part]
            current[parts[-1]] = value
            return

        # Simple field
        data[field] = value

    @classmethod
    def get_context_size(cls, filtered_digest: Dict) -> int:
        """Estimate token count for the filtered digest."""
        import json
        return len(json.dumps(filtered_digest)) // 4  # Rough token estimate

    @classmethod
    def validate_agent_view(cls, agent_role: str) -> bool:
        """Check if agent role has defined view."""
        return agent_role in cls.AGENT_VIEWS
```

**Deliverables:**
- [ ] ChartDigestFilter class implemented
- [ ] All 8 agent views defined
- [ ] Nested field extraction working
- [ ] Array slicing working
- [ ] Unit tests passing

---

### Task 0.3: Apply Source Reliability Multiplier
**Duration:** 2 days

**Implementation:**
```python
# backend/reliability.py

from enum import Enum
from typing import Optional

class ReliabilitySource(Enum):
    HOSPITAL_RECORD = "hospital_record"
    BIRTH_CERTIFICATE = "birth_certificate"
    MOTHERS_MEMORY = "mothers_memory"
    APPROXIMATE = "approximate"
    RECTIFIED = "rectified"

RELIABILITY_MULTIPLIERS = {
    ReliabilitySource.HOSPITAL_RECORD: 0.95,
    ReliabilitySource.BIRTH_CERTIFICATE: 0.80,
    ReliabilitySource.MOTHERS_MEMORY: 0.55,
    ReliabilitySource.APPROXIMATE: 0.20,
    ReliabilitySource.RECTIFIED: 0.99,
}

class ReliabilityCalculator:
    """Apply source reliability multiplier to all confidence scores."""

    @staticmethod
    def get_multiplier(source: str) -> float:
        """Get multiplier for reliability source."""
        try:
            return RELIABILITY_MULTIPLIERS[ReliabilitySource(source)]
        except (ValueError, KeyError):
            return 0.80  # Default to certificate level

    @staticmethod
    def apply_to_trust(trust_score: float, source: str) -> float:
        """Apply multiplier to trust score."""
        multiplier = ReliabilityCalculator.get_multiplier(source)
        return round(trust_score * multiplier, 2)

    @staticmethod
    def apply_to_confidence(confidence: float, source: str) -> float:
        """Apply multiplier to prediction confidence."""
        multiplier = ReliabilityCalculator.get_multiplier(source)
        return round(confidence * multiplier, 2)

    @staticmethod
    def get_actual_confidence(
        text_agreement: float,      # 0-40
        similar_charts: float,      # 0-30
        timing_alignment: float,    # 0-20
        degree_precision: float,    # 0-10
        source: str
    ) -> dict:
        """
        Calculate full confidence score per blueprint formula.

        Returns:
            {
                "raw_score": 0-100,
                "multiplier": 0.20-0.99,
                "actual_confidence": 0-100,
                "breakdown": {...}
            }
        """
        raw_score = text_agreement + similar_charts + timing_alignment + degree_precision
        multiplier = ReliabilityCalculator.get_multiplier(source)
        actual = round(raw_score * multiplier, 2)

        return {
            "raw_score": raw_score,
            "multiplier": multiplier,
            "actual_confidence": actual,
            "breakdown": {
                "text_agreement": text_agreement,
                "similar_charts": similar_charts,
                "timing_alignment": timing_alignment,
                "degree_precision": degree_precision
            }
        }
```

**Update main.py endpoints:**
```python
# In trust score updates
actual_trust = ReliabilityCalculator.apply_to_trust(
    trust_score,
    chart_digest.get("reliability_source", "birth_certificate")
)

# In prediction generation
confidence = ReliabilityCalculator.get_actual_confidence(
    text_agreement=35,
    similar_charts=20,
    timing_alignment=15,
    degree_precision=8,
    source=chart_digest.get("reliability_source")
)
```

**Deliverables:**
- [ ] ReliabilityCalculator class implemented
- [ ] All endpoints using multiplier
- [ ] Frontend displaying actual vs raw confidence
- [ ] Database storing reliability_source

---

### Task 0.4: Fix Life River Dasha Bands
**Duration:** 2 days

**Implementation:**
```jsx
// frontend/src/screens/LifeRiver.jsx - Updated

import { useMemo } from 'react';
import useStore from '../store';

const DASHA_COLORS = {
  'Sun': '#fbbf24',      // Gold
  'Moon': '#e2e8f0',     // Silver
  'Mars': '#ef4444',     // Red
  'Mercury': '#22c55e',  // Green
  'Jupiter': '#8b5cf6',  // Purple
  'Venus': '#ec4899',    // Pink
  'Saturn': '#64748b',   // Slate
  'Rahu': '#6366f1',     // Indigo
  'Ketu': '#78716c',     // Stone
};

const DASHA_YEARS = {
  'Ketu': 7, 'Venus': 20, 'Sun': 6, 'Moon': 10,
  'Mars': 7, 'Rahu': 18, 'Jupiter': 16, 'Saturn': 19, 'Mercury': 17
};

export default function LifeRiver() {
  const { chartDigest, birthData } = useStore();

  // Calculate dasha sequence from chart data
  const dashaSequence = useMemo(() => {
    if (!chartDigest?.active_dasha || !birthData?.dob) return [];

    const birthYear = new Date(birthData.dob).getFullYear();
    const sequence = [];

    // Get the starting dasha from chart
    const startDasha = chartDigest.active_dasha.maha_dasha;
    const dashaOrder = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury'];

    // Find starting index
    let startIdx = dashaOrder.indexOf(startDasha);
    if (startIdx === -1) startIdx = 0;

    // Calculate remaining years in first dasha
    const firstDashaStart = chartDigest.active_dasha.start
      ? parseInt(chartDigest.active_dasha.start.split('-')[0])
      : birthYear;

    let currentYear = birthYear;

    // Build 120-year sequence
    for (let cycle = 0; cycle < 2; cycle++) {
      for (let i = 0; i < 9; i++) {
        const idx = (startIdx + i) % 9;
        const planet = dashaOrder[idx];
        const years = DASHA_YEARS[planet];

        sequence.push({
          planet,
          startYear: currentYear,
          endYear: currentYear + years,
          color: DASHA_COLORS[planet],
          years
        });

        currentYear += years;

        // Stop if we've gone 100+ years from birth
        if (currentYear > birthYear + 100) break;
      }
    }

    return sequence;
  }, [chartDigest, birthData]);

  // ... rest of component using real dashaSequence
}
```

**Deliverables:**
- [ ] Dasha bands computed from chart_digest
- [ ] Correct colors per planet
- [ ] Birth year to 100 years coverage
- [ ] Current year marker accurate
- [ ] Event pins snap to correct dasha

---

### Task 0.5: Add Session State Tracking Table
**Duration:** 2 days

**Implementation:**
```sql
-- Session state machine tracking
CREATE TABLE session_states (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(100) NOT NULL REFERENCES users(session_id),
    current_state VARCHAR(50) NOT NULL DEFAULT 'INIT',
    previous_state VARCHAR(50),
    lagna_confirmed BOOLEAN DEFAULT FALSE,
    events_confirmed INTEGER DEFAULT 0,
    trust_score FLOAT DEFAULT 0,
    reliability_multiplier FLOAT DEFAULT 0.80,
    chart_computed BOOLEAN DEFAULT FALSE,
    predictions_unlocked BOOLEAN DEFAULT FALSE,
    state_data JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    CONSTRAINT valid_state CHECK (current_state IN (
        'INIT', 'COMPUTING', 'LAGNA_VERIFY', 'OBSERVING',
        'RECTIFYING', 'VALIDATING', 'RESEARCHING',
        'PREDICTING', 'DELIVERED', 'LEARNING'
    ))
);

-- State transition log for debugging
CREATE TABLE state_transitions (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(100) NOT NULL,
    from_state VARCHAR(50) NOT NULL,
    to_state VARCHAR(50) NOT NULL,
    trigger_event VARCHAR(100),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_session_state ON session_states(session_id);
CREATE INDEX idx_transitions_session ON state_transitions(session_id);
```

```python
# backend/session_state.py

from enum import Enum
from typing import Optional, Dict, Any
from database import fetch_one, execute

class SessionState(Enum):
    INIT = "INIT"
    COMPUTING = "COMPUTING"
    LAGNA_VERIFY = "LAGNA_VERIFY"
    OBSERVING = "OBSERVING"
    RECTIFYING = "RECTIFYING"
    VALIDATING = "VALIDATING"
    RESEARCHING = "RESEARCHING"
    PREDICTING = "PREDICTING"
    DELIVERED = "DELIVERED"
    LEARNING = "LEARNING"

# Valid state transitions
VALID_TRANSITIONS = {
    SessionState.INIT: [SessionState.COMPUTING],
    SessionState.COMPUTING: [SessionState.LAGNA_VERIFY],
    SessionState.LAGNA_VERIFY: [SessionState.OBSERVING, SessionState.RECTIFYING],
    SessionState.OBSERVING: [SessionState.VALIDATING, SessionState.RECTIFYING],
    SessionState.RECTIFYING: [SessionState.LAGNA_VERIFY],
    SessionState.VALIDATING: [SessionState.RESEARCHING, SessionState.RECTIFYING],
    SessionState.RESEARCHING: [SessionState.PREDICTING],
    SessionState.PREDICTING: [SessionState.DELIVERED],
    SessionState.DELIVERED: [SessionState.LEARNING, SessionState.RESEARCHING],
    SessionState.LEARNING: [SessionState.DELIVERED],
}

class SessionStateManager:
    """Manage session state machine transitions."""

    @staticmethod
    async def get_state(session_id: str) -> Optional[Dict]:
        return await fetch_one(
            "SELECT * FROM session_states WHERE session_id = $1",
            session_id
        )

    @staticmethod
    async def create_state(session_id: str) -> Dict:
        return await fetch_one("""
            INSERT INTO session_states (session_id, current_state)
            VALUES ($1, 'INIT')
            ON CONFLICT (session_id) DO NOTHING
            RETURNING *
        """, session_id)

    @staticmethod
    async def transition(
        session_id: str,
        to_state: SessionState,
        trigger: str = None,
        metadata: Dict = None
    ) -> bool:
        """Attempt state transition, returns success."""
        current = await SessionStateManager.get_state(session_id)
        if not current:
            return False

        from_state = SessionState(current['current_state'])

        # Validate transition
        if to_state not in VALID_TRANSITIONS.get(from_state, []):
            return False

        # Log transition
        await execute("""
            INSERT INTO state_transitions
            (session_id, from_state, to_state, trigger_event, metadata)
            VALUES ($1, $2, $3, $4, $5)
        """, session_id, from_state.value, to_state.value, trigger, metadata or {})

        # Update state
        await execute("""
            UPDATE session_states
            SET current_state = $2, previous_state = $3, updated_at = NOW()
            WHERE session_id = $1
        """, session_id, to_state.value, from_state.value)

        return True

    @staticmethod
    async def can_predict(session_id: str) -> tuple[bool, str]:
        """Check if session can access predictions."""
        state = await SessionStateManager.get_state(session_id)
        if not state:
            return False, "Session not found"

        if not state['lagna_confirmed']:
            return False, "Lagna not confirmed"

        if state['events_confirmed'] < 3:
            return False, f"Need {3 - state['events_confirmed']} more confirmed events"

        actual_trust = state['trust_score'] * state['reliability_multiplier']
        if actual_trust < 65:
            return False, f"Trust score {actual_trust:.1f}% (need 65%)"

        return True, "Predictions unlocked"
```

**Deliverables:**
- [ ] session_states table created
- [ ] state_transitions table created
- [ ] SessionStateManager class working
- [ ] Valid transitions enforced
- [ ] Prediction gate checking all 3 conditions

---

### Phase 0: Quality Check & Validation

#### Quality Checklist
- [ ] All SQL migrations run without errors
- [ ] pgvector extension functional (test similarity query)
- [ ] ChartDigestFilter returns correct subset for each agent
- [ ] Reliability multiplier applied to all trust/confidence outputs
- [ ] Life River shows real dasha bands from chart
- [ ] State transitions logged correctly

#### Architecture Testing
```python
# tests/test_phase0.py

import pytest
from backend.chart_digest_filter import ChartDigestFilter
from backend.reliability import ReliabilityCalculator
from backend.session_state import SessionStateManager, SessionState

class TestChartDigestFilter:
    def test_lagna_verify_view(self):
        full_digest = {
            "lagna": "Scorpio",
            "lagna_degree": 12.5,
            "planets": {"Moon": {...}, "Sun": {...}},
            "yogas": [{"name": "Gaja-Kesari"}],
            "house_lords": {...}
        }
        filtered = ChartDigestFilter.filter(full_digest, "lagna_verify")

        assert "lagna" in filtered
        assert "lagna_degree" in filtered
        assert "yogas" not in filtered  # Should be excluded
        assert "house_lords" not in filtered

    def test_prediction_view_limits_yogas(self):
        full_digest = {"yogas": [{"name": f"Yoga{i}"} for i in range(20)]}
        filtered = ChartDigestFilter.filter(full_digest, "prediction")

        assert len(filtered["yogas"]) == 10  # Limited to 0:10

class TestReliabilityCalculator:
    def test_hospital_multiplier(self):
        assert ReliabilityCalculator.get_multiplier("hospital_record") == 0.95

    def test_actual_confidence(self):
        result = ReliabilityCalculator.get_actual_confidence(
            text_agreement=40, similar_charts=30,
            timing_alignment=20, degree_precision=10,
            source="mothers_memory"
        )
        assert result["raw_score"] == 100
        assert result["multiplier"] == 0.55
        assert result["actual_confidence"] == 55.0

class TestSessionState:
    @pytest.mark.asyncio
    async def test_valid_transition(self):
        # INIT -> COMPUTING should succeed
        result = await SessionStateManager.transition(
            "test_session", SessionState.COMPUTING
        )
        assert result == True

    @pytest.mark.asyncio
    async def test_invalid_transition(self):
        # INIT -> PREDICTING should fail
        result = await SessionStateManager.transition(
            "test_session", SessionState.PREDICTING
        )
        assert result == False
```

#### Review Criteria
| Criteria | Pass | Fail |
|----------|------|------|
| pgvector similarity search < 100ms | ✓ | Response > 500ms |
| ChartDigestFilter reduces context by 60%+ | ✓ | < 40% reduction |
| Reliability multiplier visible in UI | ✓ | Raw scores shown |
| State transitions logged | ✓ | Missing logs |
| All tests passing | ✓ | Any failures |

---

## PHASE 1: Core Computation Expansion
**Duration:** 4 Weeks
**Goal:** Complete chart computation to blueprint spec

### Task 1.1: Implement Navamsa (D-9) Computation
**Duration:** 4 days

**Implementation:**
```python
# backend/chart_service.py - Add D-9 computation

def compute_navamsa(rasi_longitude: float) -> dict:
    """
    Compute Navamsa (D-9) position from Rasi longitude.

    Navamsa divides each sign into 9 parts (3°20' each).
    The navamsa sequence starts from Aries for movable signs,
    Leo for fixed signs, and Sagittarius for dual signs.
    """
    sign_num = int(rasi_longitude // 30)  # 0-11
    degree_in_sign = rasi_longitude % 30
    navamsa_num = int(degree_in_sign // 3.333333)  # 0-8 (9 divisions)

    # Determine starting navamsa based on sign type
    MOVABLE_SIGNS = [0, 3, 6, 9]    # Aries, Cancer, Libra, Capricorn
    FIXED_SIGNS = [1, 4, 7, 10]      # Taurus, Leo, Scorpio, Aquarius
    DUAL_SIGNS = [2, 5, 8, 11]       # Gemini, Virgo, Sagittarius, Pisces

    if sign_num in MOVABLE_SIGNS:
        start_navamsa = 0  # Aries
    elif sign_num in FIXED_SIGNS:
        start_navamsa = 4  # Leo
    else:
        start_navamsa = 8  # Sagittarius

    navamsa_sign_num = (start_navamsa + navamsa_num) % 12
    navamsa_sign = SIGNS[navamsa_sign_num]

    # Check for Vargottama (same sign in D-1 and D-9)
    is_vargottama = (sign_num == navamsa_sign_num)

    # Check for Pushkara Navamsa (auspicious navamsas)
    PUSHKARA_NAVAMSAS = {
        'Aries': [7], 'Taurus': [3, 4], 'Gemini': [6],
        'Cancer': [1, 5], 'Leo': [5], 'Virgo': [6],
        'Libra': [7], 'Scorpio': [4], 'Sagittarius': [5, 9],
        'Capricorn': [2, 6], 'Aquarius': [2, 9], 'Pisces': [9]
    }
    is_pushkara = navamsa_num + 1 in PUSHKARA_NAVAMSAS.get(SIGNS[sign_num], [])

    return {
        "d9_sign": navamsa_sign,
        "d9_sign_num": navamsa_sign_num,
        "navamsa_num": navamsa_num + 1,  # 1-9
        "is_vargottama": is_vargottama,
        "is_pushkara": is_pushkara,
        "d9_lord": SIGN_LORDS[navamsa_sign]
    }

def compute_all_d9_positions(planets: dict) -> dict:
    """Compute D-9 positions for all planets."""
    d9_positions = {}
    for planet_name, planet_data in planets.items():
        if "longitude" in planet_data:
            d9 = compute_navamsa(planet_data["longitude"])
            d9_positions[planet_name] = {
                **d9,
                "d1_sign": planet_data["sign"],
                "d1_dignity": planet_data.get("dignity", ""),
                "d9_dignity": get_dignity(planet_name, d9["d9_sign"])
            }
    return d9_positions

def get_d9_strength_modifier(d9_positions: dict, planet: str) -> float:
    """
    Calculate D-9 modification factor for predictions.

    Returns multiplier:
    - 1.2 if Vargottama
    - 1.1 if strong D9 compensates weak D1
    - 0.85 if weak D9 undermines strong D1
    - 1.0 otherwise
    """
    if planet not in d9_positions:
        return 1.0

    d9 = d9_positions[planet]

    if d9["is_vargottama"]:
        return 1.2  # Maximum strength

    if d9["is_pushkara"]:
        return 1.1  # Auspicious

    d1_strong = d9["d1_dignity"] in ["exalted", "own", "moolatrikona"]
    d9_strong = d9["d9_dignity"] in ["exalted", "own", "moolatrikona"]
    d9_weak = d9["d9_dignity"] == "debilitated"

    if d1_strong and d9_weak:
        return 0.85  # D9 undermines D1

    if not d1_strong and d9_strong:
        return 1.1  # Late delivery - promise eventually fulfilled

    return 1.0
```

**Deliverables:**
- [ ] compute_navamsa() function working
- [ ] All 9 planets have D-9 positions
- [ ] Vargottama detection working
- [ ] Pushkara Navamsa detection working
- [ ] D-9 strength modifier applied to predictions

---

### Task 1.2: Implement Special Lagnas
**Duration:** 4 days

**Implementation:**
```python
# backend/special_lagnas.py

def compute_arudha_lagna(lagna_sign_num: int, house_lords: dict, planets: dict) -> dict:
    """
    Compute Arudha Lagna (AL) - how the world perceives you.

    AL = Count from Lagna lord to Lagna lord's position,
         then count same distance from that position.
    """
    lagna_lord = house_lords["1"]
    lord_house = get_planet_house(planets[lagna_lord], lagna_sign_num)

    # Count from Lagna to lord's house
    distance = lord_house  # 1-12

    # Count same distance from lord's house
    al_house = ((lord_house - 1 + distance - 1) % 12) + 1

    # Exception: If AL falls in 1st or 7th from Lagna, move to 10th/4th
    if al_house == 1:
        al_house = 10
    elif al_house == 7:
        al_house = 4

    al_sign_num = (lagna_sign_num + al_house - 1) % 12

    return {
        "house": al_house,
        "sign": SIGNS[al_sign_num],
        "sign_num": al_sign_num,
        "lord": SIGN_LORDS[SIGNS[al_sign_num]],
        "interpretation": "World perceives you through this sign's qualities"
    }

def compute_upapada_lagna(lagna_sign_num: int, house_lords: dict, planets: dict) -> dict:
    """
    Compute Upapada Lagna (UL) - Arudha of 12th house.
    Shows spouse/marriage circumstances.
    """
    twelfth_lord = house_lords["12"]
    lord_house = get_planet_house(planets[twelfth_lord], lagna_sign_num)

    # Count from 12th to lord, then same from lord
    twelfth_house = 12
    distance = ((lord_house - twelfth_house) % 12) + 1
    ul_house = ((lord_house - 1 + distance - 1) % 12) + 1

    # Exception handling
    if ul_house == 12:
        ul_house = 9
    elif ul_house == 6:
        ul_house = 3

    ul_sign_num = (lagna_sign_num + ul_house - 1) % 12

    return {
        "house": ul_house,
        "sign": SIGNS[ul_sign_num],
        "sign_num": ul_sign_num,
        "lord": SIGN_LORDS[SIGNS[ul_sign_num]],
        "interpretation": "Marriage/spouse qualities shown by this sign"
    }

def compute_hora_lagna(jd: float, lagna_longitude: float) -> dict:
    """
    Compute Hora Lagna (HL) - wealth and prosperity indicator.
    HL moves one sign per hora (hour).
    """
    # Get birth time fraction of day
    time_fraction = jd % 1.0
    hours_from_sunrise = time_fraction * 24 - 6  # Approximate sunrise at 6am

    # HL advances one sign per hour from Sun's position
    sun_sign = int(lagna_longitude // 30)  # Simplified
    hl_sign_num = (sun_sign + int(hours_from_sunrise)) % 12

    return {
        "sign": SIGNS[hl_sign_num],
        "sign_num": hl_sign_num,
        "lord": SIGN_LORDS[SIGNS[hl_sign_num]],
        "interpretation": "Wealth accumulation through this sign's significations"
    }

def compute_ghati_lagna(jd: float, lagna_longitude: float) -> dict:
    """
    Compute Ghati Lagna (GL) - power, authority, fame.
    GL moves one sign per ghati (24 minutes).
    """
    time_fraction = jd % 1.0
    ghatis_from_sunrise = (time_fraction * 24 - 6) * 2.5  # 2.5 ghatis per hour

    sun_sign = int(lagna_longitude // 30)
    gl_sign_num = (sun_sign + int(ghatis_from_sunrise)) % 12

    return {
        "sign": SIGNS[gl_sign_num],
        "sign_num": gl_sign_num,
        "lord": SIGN_LORDS[SIGNS[gl_sign_num]],
        "interpretation": "Authority and recognition through this sign"
    }

def compute_all_special_lagnas(
    jd: float,
    lagna_sign_num: int,
    lagna_longitude: float,
    house_lords: dict,
    planets: dict
) -> dict:
    """Compute all special lagnas for complete chart analysis."""
    return {
        "arudha_lagna": compute_arudha_lagna(lagna_sign_num, house_lords, planets),
        "upapada_lagna": compute_upapada_lagna(lagna_sign_num, house_lords, planets),
        "hora_lagna": compute_hora_lagna(jd, lagna_longitude),
        "ghati_lagna": compute_ghati_lagna(jd, lagna_longitude),
    }
```

**Deliverables:**
- [ ] Arudha Lagna (AL) computed
- [ ] Upapada Lagna (UL) computed
- [ ] Hora Lagna (HL) computed
- [ ] Ghati Lagna (GL) computed
- [ ] Exception rules applied (AL in 1/7)

---

### Task 1.3: Implement Jaimini Karakas
**Duration:** 3 days

**Implementation:**
```python
# backend/jaimini_karakas.py

def compute_chara_karakas(planets: dict) -> dict:
    """
    Compute Chara (moveable) Karakas based on degree.

    The planet with highest degree becomes Atmakaraka (soul),
    next highest is Amatyakaraka (career advisor), etc.

    Excludes Rahu/Ketu as per Parashara.
    """
    # Get degrees for 7 planets (exclude Rahu/Ketu)
    planet_degrees = []
    for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
        if planet in planets:
            degree_in_sign = planets[planet].get("degree", 0)
            planet_degrees.append((planet, degree_in_sign))

    # Sort by degree descending
    planet_degrees.sort(key=lambda x: x[1], reverse=True)

    karaka_names = [
        ("atmakaraka", "Soul, self, life purpose"),
        ("amatyakaraka", "Career, advisor, profession quality"),
        ("bhratrikaraka", "Siblings, courage, initiatives"),
        ("matrikaraka", "Mother, nurturing, emotions"),
        ("pitrikaraka", "Father, authority, dharma"),
        ("putrakaraka", "Children, creativity, intelligence"),
        ("gnatikaraka", "Competitors, diseases, obstacles"),
        ("darakaraka", "Spouse, partnerships, desires")
    ]

    karakas = {}
    for i, (planet, degree) in enumerate(planet_degrees):
        if i < len(karaka_names):
            name, meaning = karaka_names[i]
            karakas[name] = {
                "planet": planet,
                "degree": degree,
                "meaning": meaning,
                "sign": planets[planet]["sign"],
                "house": planets[planet].get("house", 0)
            }

    return karakas

def get_karaka_interpretation(karakas: dict, topic: str) -> str:
    """Get interpretation for specific life area based on karakas."""

    if topic == "spouse":
        dk = karakas.get("darakaraka", {})
        return f"Darakaraka is {dk.get('planet', 'unknown')} in {dk.get('sign', 'unknown')}. " \
               f"Spouse qualities: {PLANET_SPOUSE_QUALITIES.get(dk.get('planet'), 'unknown')}"

    if topic == "career":
        amk = karakas.get("amatyakaraka", {})
        return f"Amatyakaraka is {amk.get('planet', 'unknown')}. " \
               f"Career nature: {PLANET_CAREER_QUALITIES.get(amk.get('planet'), 'unknown')}"

    if topic == "soul_purpose":
        ak = karakas.get("atmakaraka", {})
        return f"Atmakaraka is {ak.get('planet', 'unknown')}. " \
               f"Life lesson: {ATMAKARAKA_LESSONS.get(ak.get('planet'), 'unknown')}"

    return ""

ATMAKARAKA_LESSONS = {
    'Sun': 'Learning humility, ego dissolution, then becoming authority',
    'Moon': 'Emotional balance, family karma, nurturing without attachment',
    'Mars': 'Controlling aggression, courage without violence, discipline',
    'Mercury': 'Communication clarity, intellectual honesty, service',
    'Jupiter': 'Expansion with wisdom, generosity without expectation',
    'Venus': 'Relationship balance, desire management, aesthetic refinement',
    'Saturn': 'Patience, hard work, accepting delays, karmic debts'
}
```

**Deliverables:**
- [ ] All 8 Chara Karakas computed
- [ ] Correct degree-based ordering
- [ ] Karaka interpretations available
- [ ] Spouse description from Darakaraka
- [ ] Soul purpose from Atmakaraka

---

### Task 1.4: Implement Gochara (Transits from Moon)
**Duration:** 5 days

**Implementation:**
```python
# backend/gochara.py

import swisseph as swe
from datetime import datetime, timedelta

def get_current_planetary_positions(date: datetime = None) -> dict:
    """Get current positions of all planets."""
    if date is None:
        date = datetime.utcnow()

    jd = swe.julday(date.year, date.month, date.day,
                    date.hour + date.minute/60)

    positions = {}
    for planet_name, planet_id in SWE_PLANETS.items():
        pos, _ = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL)
        lon = pos[0]
        sign_num = int(lon // 30)

        positions[planet_name] = {
            "longitude": lon,
            "sign": SIGNS[sign_num],
            "sign_num": sign_num,
            "degree": lon % 30,
            "is_retrograde": pos[3] < 0  # Negative speed = retrograde
        }

    # Add Rahu/Ketu
    rahu_pos, _ = swe.calc_ut(jd, swe.MEAN_NODE, swe.FLG_SIDEREAL)
    positions["Rahu"] = {
        "longitude": rahu_pos[0],
        "sign": SIGNS[int(rahu_pos[0] // 30)],
        "sign_num": int(rahu_pos[0] // 30)
    }
    positions["Ketu"] = {
        "longitude": (rahu_pos[0] + 180) % 360,
        "sign": SIGNS[int(((rahu_pos[0] + 180) % 360) // 30)],
        "sign_num": int(((rahu_pos[0] + 180) % 360) // 30)
    }

    return positions

def compute_gochara_from_moon(moon_sign_num: int, transit_positions: dict) -> dict:
    """
    Compute transit positions FROM MOON SIGN (Janma Rasi).
    This is the traditional Vedic method, NOT from Lagna.
    """
    gochara = {}

    for planet, pos in transit_positions.items():
        transit_sign_num = pos["sign_num"]
        house_from_moon = ((transit_sign_num - moon_sign_num) % 12) + 1

        # Get Vedha (obstruction) points
        vedha_house = VEDHA_POINTS.get(planet, {}).get(house_from_moon)

        # Check if favorable
        favorable_houses = GOCHARA_FAVORABLE.get(planet, [])
        is_favorable = house_from_moon in favorable_houses

        # Check for Sade-Sati (Saturn in 12th, 1st, or 2nd from Moon)
        sade_sati_phase = None
        if planet == "Saturn":
            if house_from_moon == 12:
                sade_sati_phase = "rising"
            elif house_from_moon == 1:
                sade_sati_phase = "peak"
            elif house_from_moon == 2:
                sade_sati_phase = "setting"

        gochara[planet] = {
            "house_from_moon": house_from_moon,
            "sign": pos["sign"],
            "is_favorable": is_favorable,
            "is_retrograde": pos.get("is_retrograde", False),
            "vedha_house": vedha_house,
            "sade_sati_phase": sade_sati_phase,
            "interpretation": get_gochara_interpretation(planet, house_from_moon)
        }

    return gochara

# Favorable houses for each planet from Moon
GOCHARA_FAVORABLE = {
    'Sun': [3, 6, 10, 11],
    'Moon': [1, 3, 6, 7, 10, 11],
    'Mars': [3, 6, 11],
    'Mercury': [2, 4, 6, 8, 10, 11],
    'Jupiter': [2, 5, 7, 9, 11],
    'Venus': [1, 2, 3, 4, 5, 8, 9, 11, 12],
    'Saturn': [3, 6, 11],
    'Rahu': [3, 6, 10, 11],
    'Ketu': [3, 6, 11]
}

# Vedha (obstruction) points
VEDHA_POINTS = {
    'Sun': {3: 9, 6: 12, 10: 4, 11: 5},
    'Moon': {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8},
    # ... complete for all planets
}

def get_gochara_interpretation(planet: str, house: int) -> str:
    """Get interpretation for transit position."""
    interpretations = GOCHARA_INTERPRETATIONS.get(planet, {})
    return interpretations.get(house, f"{planet} transiting {house}th from Moon")

GOCHARA_INTERPRETATIONS = {
    'Saturn': {
        1: "Sade-Sati peak: mental stress, health concerns, major life changes",
        3: "Favorable: courage, overcoming obstacles, gains from efforts",
        6: "Favorable: victory over enemies, health improvement",
        7: "Ashtama Shani: relationship challenges, travel obstacles",
        8: "Kantaka Shani: obstacles, delays, health issues",
        10: "Career pressure, authority challenges",
        11: "Gains, fulfillment of desires, income increase",
        12: "Sade-Sati beginning: expenses, changes, introspection"
    },
    'Jupiter': {
        2: "Wealth increase, family growth, good speech",
        5: "Children prosperity, intelligence, romance",
        7: "Marriage, partnerships, spouse happiness",
        9: "Luck, father prosperity, spiritual growth",
        11: "Maximum gains, goal achievement, social success"
    },
    # ... complete for all planets
}

def compute_gochara_forecast(chart_digest: dict, months_ahead: int = 12) -> list:
    """Generate transit forecast for coming months."""
    moon_sign_num = SIGN_TO_NUM[chart_digest["planets"]["Moon"]["sign"]]

    forecasts = []
    current_date = datetime.utcnow()

    for month in range(months_ahead):
        target_date = current_date + timedelta(days=30 * month)
        positions = get_current_planetary_positions(target_date)
        gochara = compute_gochara_from_moon(moon_sign_num, positions)

        # Find significant transits
        significant = []
        for planet, data in gochara.items():
            if data.get("sade_sati_phase"):
                significant.append(f"Sade-Sati {data['sade_sati_phase']}")
            if planet in ["Jupiter", "Saturn"] and data["is_favorable"]:
                significant.append(f"{planet} favorable in {data['house_from_moon']}th")

        if significant:
            forecasts.append({
                "month": target_date.strftime("%Y-%m"),
                "events": significant,
                "gochara": gochara
            })

    return forecasts
```

**Deliverables:**
- [ ] Current planetary positions computed
- [ ] Houses FROM MOON calculated
- [ ] Sade-Sati detection working
- [ ] Favorable/unfavorable assessment
- [ ] 12-month forecast generation

---

### Task 1.5: Implement Tajaka Annual Chart
**Duration:** 4 days

**Implementation:**
```python
# backend/tajaka.py

import swisseph as swe
from datetime import datetime

def compute_solar_return(birth_data: dict, year: int) -> dict:
    """
    Compute Tajaka (Varshaphal) chart for a specific year.

    The solar return is the exact moment when Sun returns to
    its natal degree each year.
    """
    # Get natal Sun position
    natal_jd = get_julian_day(birth_data["dob"], birth_data["tob"],
                              birth_data.get("tz", 5.5))
    natal_sun, _ = swe.calc_ut(natal_jd, swe.SUN, swe.FLG_SIDEREAL)
    natal_sun_lon = natal_sun[0]

    # Find exact moment of solar return for target year
    # Start searching from birthday
    search_start = datetime(year,
                            int(birth_data["dob"].split("-")[1]),
                            int(birth_data["dob"].split("-")[2]))

    solar_return_jd = find_solar_return(natal_sun_lon, search_start)

    # Compute Varshaphal chart at this moment
    lat = birth_data.get("lat", 21.1458)
    lon = birth_data.get("lon", 79.0882)

    return compute_varshaphal_chart(solar_return_jd, lat, lon, natal_sun_lon, birth_data)

def find_solar_return(target_longitude: float, start_date: datetime) -> float:
    """Binary search for exact solar return moment."""
    jd_start = swe.julday(start_date.year, start_date.month, start_date.day, 12)

    # Search within ±3 days of birthday
    for offset in range(-3, 4):
        jd = jd_start + offset
        sun_pos, _ = swe.calc_ut(jd, swe.SUN, swe.FLG_SIDEREAL)

        if abs(sun_pos[0] - target_longitude) < 0.01:
            # Refine to exact degree
            return refine_solar_return(jd, target_longitude)

    return jd_start  # Fallback

def compute_varshaphal_chart(jd: float, lat: float, lon: float,
                             natal_sun: float, birth_data: dict) -> dict:
    """Compute full Varshaphal (annual) chart."""

    # Compute Varshaphal Lagna
    cusps, ascmc = swe.houses_ex(jd, lat, lon, b'P', swe.FLG_SIDEREAL)
    varsha_lagna_lon = cusps[0]
    varsha_lagna_sign = SIGNS[int(varsha_lagna_lon // 30)]

    # Compute Muntha
    # Muntha moves one house per year from natal Lagna
    natal_lagna = birth_data.get("lagna_sign_num", 0)
    birth_year = int(birth_data["dob"].split("-")[0])
    year = int(swe.revjul(jd)[0])
    years_elapsed = year - birth_year

    muntha_house = ((natal_lagna + years_elapsed - 1) % 12) + 1
    muntha_sign = SIGNS[(natal_lagna + years_elapsed - 1) % 12]

    # Compute Year Lord (Varshesh)
    # Complex calculation based on weekday + hora at solar return
    year_lord = compute_year_lord(jd)

    # Compute planetary positions at solar return
    planets = {}
    for planet_name, planet_id in SWE_PLANETS.items():
        pos, _ = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL)
        sign_num = int(pos[0] // 30)
        planets[planet_name] = {
            "longitude": pos[0],
            "sign": SIGNS[sign_num],
            "degree": pos[0] % 30,
            "house": ((sign_num - int(varsha_lagna_lon // 30)) % 12) + 1
        }

    # Compute Sahams (Arabic Parts)
    sahams = compute_sahams(planets, varsha_lagna_lon)

    return {
        "year": year,
        "solar_return_jd": jd,
        "varshaphal_lagna": {
            "sign": varsha_lagna_sign,
            "degree": varsha_lagna_lon % 30,
            "lord": SIGN_LORDS[varsha_lagna_sign]
        },
        "muntha": {
            "house": muntha_house,
            "sign": muntha_sign,
            "interpretation": get_muntha_interpretation(muntha_house)
        },
        "year_lord": {
            "planet": year_lord,
            "interpretation": f"Year governed by {year_lord}"
        },
        "planets": planets,
        "sahams": sahams,
        "quarterly_prediction": get_quarterly_breakdown(muntha_house, year_lord)
    }

def get_muntha_interpretation(house: int) -> str:
    """Get interpretation for Muntha position."""
    interpretations = {
        1: "Personal year - focus on self, health, new beginnings",
        2: "Wealth focus - family matters, speech, accumulated resources",
        3: "Courage year - siblings, short travels, communications",
        4: "Home focus - property, mother, vehicles, comfort",
        5: "Creative year - children, romance, speculation, intelligence",
        6: "Service year - health challenges, enemies, debts, work",
        7: "Partnership year - marriage, business partners, public dealings",
        8: "Transformation year - changes, inheritance, research, occult",
        9: "Fortune year - luck, father, higher learning, long travels",
        10: "Career peak - profession, status, public recognition",
        11: "Gains year - income, friends, elder siblings, aspirations",
        12: "Spiritual year - expenses, foreign, losses, liberation"
    }
    return interpretations.get(house, "")

def get_quarterly_breakdown(muntha_house: int, year_lord: str) -> dict:
    """Break down annual predictions into quarters."""
    base_theme = get_muntha_interpretation(muntha_house)

    return {
        "Q1": f"Year begins with {year_lord} energy: {PLANET_THEMES[year_lord]}",
        "Q2": f"Building momentum in {base_theme.split('-')[0].lower()} matters",
        "Q3": f"Peak activity period for Muntha {muntha_house}th house themes",
        "Q4": f"Consolidation and preparation for next annual cycle"
    }

PLANET_THEMES = {
    'Sun': 'authority, career visibility, father matters',
    'Moon': 'emotional fluctuations, public dealings, mother',
    'Mars': 'energy, action, property, siblings',
    'Mercury': 'communication, business, learning',
    'Jupiter': 'expansion, wisdom, children, fortune',
    'Venus': 'relationships, creativity, luxury, vehicles',
    'Saturn': 'discipline, delays, hard work, structure'
}
```

**Deliverables:**
- [ ] Solar return moment computed
- [ ] Varshaphal Lagna calculated
- [ ] Muntha position computed
- [ ] Year Lord identified
- [ ] Quarterly breakdown available

---

### Phase 1: Quality Check & Validation

#### Quality Checklist
- [ ] D-9 matches manual calculation for 5 test charts
- [ ] Vargottama planets correctly identified
- [ ] Special Lagnas computed (compare with JHora software)
- [ ] All 8 Karakas assigned correctly by degree
- [ ] Gochara houses FROM MOON (not Lagna)
- [ ] Sade-Sati detected for Saturn in 12/1/2 from Moon
- [ ] Solar return within 1 minute of actual

#### Architecture Testing
```python
# tests/test_phase1.py

class TestNavamsa:
    def test_vargottama_detection(self):
        # Planet at 5° Aries should be in Aries navamsa (Vargottama)
        result = compute_navamsa(5.0)  # 5° Aries
        assert result["d9_sign"] == "Aries"
        assert result["is_vargottama"] == True

    def test_pushkara_navamsa(self):
        # Specific degrees that are Pushkara
        result = compute_navamsa(93.33)  # 3°20' Cancer = 1st navamsa
        assert result["is_pushkara"] == True

class TestGochara:
    def test_from_moon_not_lagna(self):
        moon_sign = 4  # Leo
        transit = {"Saturn": {"sign_num": 3}}  # Cancer

        gochara = compute_gochara_from_moon(moon_sign, transit)

        # Cancer is 12th from Leo
        assert gochara["Saturn"]["house_from_moon"] == 12
        assert gochara["Saturn"]["sade_sati_phase"] == "rising"

    def test_sade_sati_phases(self):
        moon_sign = 4  # Leo

        # Saturn in Cancer (12th) = rising
        assert compute_sade_sati(moon_sign, 3) == "rising"
        # Saturn in Leo (1st) = peak
        assert compute_sade_sati(moon_sign, 4) == "peak"
        # Saturn in Virgo (2nd) = setting
        assert compute_sade_sati(moon_sign, 5) == "setting"

class TestTajaka:
    def test_muntha_progression(self):
        birth_data = {"dob": "1988-03-15", "lagna_sign_num": 7}  # Scorpio

        # Year 1: Muntha in 1st (Scorpio)
        # Year 2: Muntha in 2nd (Sagittarius)
        # etc.

        result = compute_varshaphal_chart(..., birth_data)
        expected_muntha = ((7 + years_elapsed - 1) % 12) + 1
        assert result["muntha"]["house"] == expected_muntha
```

#### Review Criteria
| Criteria | Pass | Fail |
|----------|------|------|
| D-9 computation matches PyJHora | ✓ | > 1° difference |
| All 8 Karakas computed | ✓ | Missing any karaka |
| Gochara FROM MOON | ✓ | Computed from Lagna |
| Sade-Sati accurate | ✓ | Wrong phase |
| Solar return within 1 hour | ✓ | > 1 hour off |
| Integration tests pass | ✓ | Any failures |

---

## PHASE 2: Agent Orchestration
**Duration:** 4 Weeks
**Goal:** Implement LangGraph state machine with 10 states

### Task 2.1: Install & Configure LangGraph
**Duration:** 3 days

**Implementation:**
```python
# backend/langgraph_setup.py

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver
from typing import TypedDict, Optional, List, Annotated
import operator

class SessionState(TypedDict):
    """Complete session state for LangGraph."""

    # Session identity
    session_id: str
    user_id: int

    # Chart data
    chart_digest: Optional[dict]
    chart_digest_filtered: dict  # Per-agent views
    d9_positions: Optional[dict]
    special_lagnas: Optional[dict]
    karakas: Optional[dict]
    gochara: Optional[dict]
    tajaka: Optional[dict]

    # Validation state
    lagna_confirmed: bool
    lagna_mismatch: bool
    events_confirmed: int
    confirmed_events: List[dict]

    # Trust & reliability
    trust_score: float
    reliability_source: str
    reliability_multiplier: float
    actual_confidence: float

    # Observable profile
    observable_profile: dict
    career_function: Optional[str]
    industry: Optional[str]
    family_descriptors: dict
    pattern_responses: List[dict]

    # Research & predictions
    research_brief: Optional[dict]
    timing_windows: List[dict]
    prediction_draft: Optional[dict]
    predictions: List[dict]

    # Rectification
    rectification_candidates: List[dict]
    selected_birth_time: Optional[str]

    # State machine
    current_state: str
    messages: Annotated[List[dict], operator.add]
    errors: List[str]

# Initialize graph
workflow = StateGraph(SessionState)

# Checkpointer for persistence
checkpointer = SqliteSaver.from_conn_string("./session_states.db")
```

**Deliverables:**
- [ ] LangGraph installed and imported
- [ ] SessionState TypedDict defined
- [ ] Checkpointer configured
- [ ] Basic StateGraph instantiated

---

### Task 2.2: Implement LAGNA_VERIFY Node
**Duration:** 4 days

**Implementation:**
```python
# backend/nodes/lagna_verify.py

from typing import Literal
from knowledge_base import get_lagna_physical_traits

async def lagna_verify_node(state: SessionState) -> dict:
    """
    LAGNA_VERIFY: First validation step after chart computation.

    Asks 2-3 physical questions based on Lagna sign.
    Hard mismatch routes to RECTIFYING.
    Confirmation proceeds to OBSERVING.
    """
    chart = state["chart_digest"]
    lagna = chart["lagna"]
    lagna_nakshatra = chart.get("lagna_nakshatra", "")

    # Get physical traits for this Lagna
    traits = get_lagna_physical_traits(lagna)

    questions = [
        {
            "id": "lagna_build",
            "question": f"Your {lagna} Lagna suggests a {traits['build']} build. Does this match your physical frame?",
            "expected": traits['build'],
            "weight": 25,
            "type": "physical"
        },
        {
            "id": "lagna_complexion",
            "question": f"The {traits['element']} element of {lagna} indicates {traits['complexion']} complexion. Is this accurate?",
            "expected": traits['complexion'],
            "weight": 20,
            "type": "physical"
        },
        {
            "id": "lagna_feature",
            "question": traits['distinguishing_question'],
            "expected": traits['distinguishing_feature'],
            "weight": 15,
            "type": "physical"
        }
    ]

    return {
        "messages": [{
            "type": "lagna_verify",
            "questions": questions,
            "lagna": lagna,
            "instruction": "Please answer these physical description questions to verify your Lagna."
        }],
        "current_state": "LAGNA_VERIFY"
    }

async def process_lagna_response(state: SessionState, responses: List[dict]) -> dict:
    """Process user responses to Lagna verification questions."""

    total_weight = 0
    matched_weight = 0
    hard_mismatches = 0

    for response in responses:
        q_weight = response.get("weight", 10)
        total_weight += q_weight

        if response["answer"] == "yes":
            matched_weight += q_weight
        elif response["answer"] == "no":
            hard_mismatches += 1
        elif response["answer"] == "partial":
            matched_weight += q_weight * 0.5

    match_ratio = matched_weight / total_weight if total_weight > 0 else 0

    # Hard mismatch: Any "not at all" on build/complexion
    if hard_mismatches >= 2 or (hard_mismatches == 1 and match_ratio < 0.4):
        return {
            "lagna_confirmed": False,
            "lagna_mismatch": True,
            "current_state": "RECTIFYING",
            "messages": [{
                "type": "lagna_mismatch",
                "content": "Physical description doesn't match. Initiating birth time investigation.",
                "match_ratio": match_ratio
            }]
        }

    # Partial match: Proceed with caution flag
    if match_ratio < 0.7:
        return {
            "lagna_confirmed": True,
            "lagna_mismatch": False,
            "trust_score": state["trust_score"] + 10,
            "current_state": "OBSERVING",
            "messages": [{
                "type": "lagna_partial",
                "content": "Partial physical match noted. Proceeding with caution flag.",
                "caution_flag": True
            }]
        }

    # Full match
    return {
        "lagna_confirmed": True,
        "lagna_mismatch": False,
        "trust_score": state["trust_score"] + 25,
        "current_state": "OBSERVING",
        "messages": [{
            "type": "lagna_confirmed",
            "content": "Lagna verified. Physical description matches chart.",
            "trust_delta": 25
        }]
    }

def get_lagna_physical_traits(lagna: str) -> dict:
    """Get expected physical traits for Lagna sign."""
    LAGNA_TRAITS = {
        "Aries": {
            "build": "medium to athletic",
            "complexion": "ruddy or wheatish",
            "element": "Fire",
            "distinguishing_feature": "mark or scar on head/face",
            "distinguishing_question": "Do you have any mark, scar, or birthmark on your head or face?"
        },
        "Taurus": {
            "build": "well-built, sturdy",
            "complexion": "fair to wheatish",
            "element": "Earth",
            "distinguishing_feature": "prominent neck or throat",
            "distinguishing_question": "Do people notice your neck, voice quality, or throat area?"
        },
        "Scorpio": {
            "build": "medium to tall, magnetic presence",
            "complexion": "wheatish to dark",
            "element": "Water",
            "distinguishing_feature": "intense or piercing eyes",
            "distinguishing_question": "Are your eyes often described as intense, piercing, or magnetic?"
        },
        # ... complete for all 12 signs
    }
    return LAGNA_TRAITS.get(lagna, {
        "build": "varies",
        "complexion": "varies",
        "element": "Unknown",
        "distinguishing_feature": "unknown",
        "distinguishing_question": "No specific feature identified"
    })
```

**Deliverables:**
- [ ] LAGNA_VERIFY node implemented
- [ ] Physical questions generated per Lagna
- [ ] Hard mismatch routing to RECTIFYING
- [ ] Partial match caution flag
- [ ] Trust delta on confirmation

---

### Task 2.3: Implement Full State Machine
**Duration:** 5 days

**Implementation:**
```python
# backend/state_machine.py

from langgraph.graph import StateGraph, END
from nodes import (
    init_node, compute_node, lagna_verify_node,
    observe_node, rectify_node, validate_node,
    research_node, timing_node, predict_node, learn_node
)

def build_session_graph() -> StateGraph:
    """Build the complete 10-state session graph."""

    workflow = StateGraph(SessionState)

    # Add all nodes
    workflow.add_node("init", init_node)
    workflow.add_node("compute", compute_node)
    workflow.add_node("lagna_verify", lagna_verify_node)
    workflow.add_node("observe", observe_node)
    workflow.add_node("rectify", rectify_node)
    workflow.add_node("validate", validate_node)
    workflow.add_node("research", research_node)
    workflow.add_node("predict", predict_node)
    workflow.add_node("learn", learn_node)

    # Set entry point
    workflow.set_entry_point("init")

    # INIT -> COMPUTE (always)
    workflow.add_edge("init", "compute")

    # COMPUTE -> LAGNA_VERIFY (always)
    workflow.add_edge("compute", "lagna_verify")

    # LAGNA_VERIFY -> OBSERVING or RECTIFYING
    workflow.add_conditional_edges(
        "lagna_verify",
        route_after_lagna_verify,
        {
            "observe": "observe",
            "rectify": "rectify"
        }
    )

    # OBSERVING -> VALIDATING (when core profile complete)
    workflow.add_conditional_edges(
        "observe",
        route_after_observe,
        {
            "validate": "validate",
            "continue": "observe"
        }
    )

    # RECTIFYING -> LAGNA_VERIFY (with new time)
    workflow.add_edge("rectify", "lagna_verify")

    # VALIDATING -> RESEARCHING or RECTIFYING
    workflow.add_conditional_edges(
        "validate",
        route_after_validate,
        {
            "research": "research",
            "rectify": "rectify",
            "continue": "validate"
        }
    )

    # RESEARCHING -> PREDICTING
    workflow.add_edge("research", "predict")

    # PREDICTING -> END (DELIVERED)
    workflow.add_conditional_edges(
        "predict",
        route_after_predict,
        {
            "end": END,
            "research": "research"  # "Why do you believe this?"
        }
    )

    return workflow.compile(checkpointer=checkpointer)

# Routing functions
def route_after_lagna_verify(state: SessionState) -> Literal["observe", "rectify"]:
    """Route based on Lagna verification result."""
    if state.get("lagna_mismatch"):
        return "rectify"
    return "observe"

def route_after_observe(state: SessionState) -> Literal["validate", "continue"]:
    """Route when observation profile is complete enough."""
    profile = state.get("observable_profile", {})

    has_career = bool(profile.get("career_function"))
    has_family = bool(profile.get("family_descriptors"))
    has_event = state.get("events_confirmed", 0) >= 1

    if has_career and (has_family or has_event):
        return "validate"
    return "continue"

def route_after_validate(state: SessionState) -> Literal["research", "rectify", "continue"]:
    """Route based on validation gate conditions."""

    trust = state.get("trust_score", 0)
    reliability = state.get("reliability_multiplier", 0.8)
    actual_trust = trust * reliability
    events = state.get("events_confirmed", 0)
    lagna_ok = state.get("lagna_confirmed", False)

    # Check gate: trust >= 65 AND events >= 3 AND lagna confirmed
    if actual_trust >= 65 and events >= 3 and lagna_ok:
        return "research"

    # Check if too many mismatches suggest rectification
    if state.get("validation_mismatches", 0) >= 3:
        return "rectify"

    return "continue"

def route_after_predict(state: SessionState) -> Literal["end", "research"]:
    """Route based on user interaction with prediction."""
    last_message = state.get("messages", [])[-1] if state.get("messages") else {}

    if last_message.get("type") == "research_request":
        return "research"

    return "end"

# Graph instance
session_graph = build_session_graph()
```

**Deliverables:**
- [ ] All 10 states implemented as nodes
- [ ] Conditional routing between states
- [ ] Gate conditions enforced (65% + 3 events + Lagna)
- [ ] State persistence via checkpointer
- [ ] Graph compiles without errors

---

### Task 2.4: Implement Agent 5 (Pattern Matching)
**Duration:** 4 days

**Implementation:**
```python
# backend/agents/pattern_matching.py

import numpy as np
from database import fetch_all
from embeddings import compute_chart_embedding, compute_life_embedding

async def pattern_matching_agent(state: SessionState) -> dict:
    """
    Agent 5: Find similar charts using dual-vector search.

    Requirements:
    - chart_embedding cosine_sim >= 0.82
    - life_embedding cosine_sim >= 0.75
    - BOTH conditions must hold
    """

    # Compute embeddings for current user
    chart_embedding = compute_chart_embedding(state["chart_digest"])
    life_embedding = compute_life_embedding(state["observable_profile"])

    # Dual-vector similarity search
    similar_profiles = await fetch_all("""
        SELECT
            u.id,
            u.session_id,
            bd.chart_digest,
            op.career_function,
            op.industry,
            p.statement as prediction,
            p.outcome,
            1 - (ce.embedding <=> $1::vector) as chart_sim,
            1 - (le.embedding <=> $2::vector) as life_sim
        FROM users u
        JOIN chart_embeddings ce ON ce.user_id = u.id
        JOIN life_embeddings le ON le.user_id = u.id
        JOIN birth_data bd ON bd.user_id = u.id
        LEFT JOIN observable_profiles op ON op.user_id = u.id
        LEFT JOIN predictions p ON p.user_id = u.id AND p.outcome IS NOT NULL
        WHERE
            u.id != $3
            AND (1 - (ce.embedding <=> $1::vector)) >= 0.82
            AND (1 - (le.embedding <=> $2::vector)) >= 0.75
        ORDER BY
            (1 - (ce.embedding <=> $1::vector)) +
            (1 - (le.embedding <=> $2::vector)) DESC
        LIMIT 10
    """, chart_embedding.tolist(), life_embedding.tolist(), state["user_id"])

    if not similar_profiles:
        return {
            "research_brief": {
                "nadi_evidence": None,
                "message": "Insufficient similar charts in database for Nadi comparison"
            },
            "messages": [{
                "type": "nadi_result",
                "found": False,
                "message": "No sufficiently similar charts found"
            }]
        }

    # Extract outcomes from similar charts
    outcomes = extract_outcomes(similar_profiles)

    # Generate Nadi evidence statement
    evidence = generate_nadi_evidence(similar_profiles, outcomes)

    return {
        "research_brief": {
            "nadi_evidence": evidence,
            "similar_count": len(similar_profiles),
            "average_chart_similarity": np.mean([p["chart_sim"] for p in similar_profiles]),
            "average_life_similarity": np.mean([p["life_sim"] for p in similar_profiles]),
            "outcome_statistics": outcomes
        },
        "messages": [{
            "type": "nadi_result",
            "found": True,
            "count": len(similar_profiles),
            "evidence": evidence["statement"]
        }]
    }

def extract_outcomes(profiles: list) -> dict:
    """Extract and aggregate outcomes from similar profiles."""
    outcomes = {
        "career": [],
        "marriage": [],
        "health": [],
        "wealth": []
    }

    for profile in profiles:
        if profile.get("prediction") and profile.get("outcome"):
            # Categorize prediction
            pred_text = profile["prediction"].lower()
            if any(w in pred_text for w in ["career", "job", "profession", "work"]):
                outcomes["career"].append({
                    "prediction": profile["prediction"],
                    "outcome": profile["outcome"],
                    "similarity": profile["chart_sim"]
                })
            # ... similar for other categories

    return outcomes

def generate_nadi_evidence(profiles: list, outcomes: dict) -> dict:
    """Generate human-readable Nadi evidence statement."""

    total = len(profiles)

    # Find dominant pattern
    career_accurate = sum(1 for o in outcomes["career"] if o["outcome"] == "accurate")

    statement_parts = []

    if total >= 5:
        statement_parts.append(f"Among {total} charts similar to yours")

    if career_accurate >= 3:
        pct = int(career_accurate / len(outcomes["career"]) * 100) if outcomes["career"] else 0
        statement_parts.append(f"{pct}% experienced career predictions that proved accurate")

    # Extract common dasha patterns
    dashas = [p["chart_digest"].get("active_dasha", {}).get("maha_dasha")
              for p in profiles if p.get("chart_digest")]
    common_dasha = max(set(dashas), key=dashas.count) if dashas else None

    if common_dasha:
        statement_parts.append(f"Most were in {common_dasha} Mahadasha")

    return {
        "statement": ". ".join(statement_parts) + "." if statement_parts else "Similar chart evidence available.",
        "sample_size": total,
        "confidence": "high" if total >= 10 else "moderate" if total >= 5 else "low"
    }
```

**Deliverables:**
- [ ] Dual-vector search query working
- [ ] Both similarity thresholds enforced (0.82 AND 0.75)
- [ ] Outcome extraction from matches
- [ ] Nadi evidence statement generated
- [ ] Handles no-match case gracefully

---

### Task 2.5: Implement Agent 7 (6-Layer Timing)
**Duration:** 5 days

**Implementation:**
```python
# backend/agents/timing_engine.py

from typing import List, Dict
from datetime import datetime
from gochara import compute_gochara_from_moon, compute_gochara_forecast
from tajaka import compute_solar_return
from ashtakavarga import get_house_bindus
from shadbala import compute_shadbala

async def timing_agent(state: SessionState) -> dict:
    """
    Agent 7: 6-Layer Timing Precision Stack

    Layer 1: Vimsottari Dasha (natal promise)
    Layer 2: Gochara from Moon (current transits)
    Layer 3: Ashtakavarga bindu gate
    Layer 4: Tajaka annual chart (sub-year precision)
    Layer 5: Degree-level precision
    Layer 6: Shadbala minimum threshold
    """

    chart = state["chart_digest"]
    moon_sign_num = SIGN_TO_NUM[chart["planets"]["Moon"]["sign"]]

    # Layer 1: Dasha Analysis
    dasha_timing = analyze_dasha_timing(chart["active_dasha"], state.get("prediction_topic"))

    # Layer 2: Gochara from Moon
    gochara = compute_gochara_from_moon(
        moon_sign_num,
        get_current_planetary_positions()
    )
    gochara_forecast = compute_gochara_forecast(chart, months_ahead=24)

    # Layer 3: Ashtakavarga Gate
    ashtakavarga_analysis = analyze_ashtakavarga(
        chart.get("ashtakavarga", {}),
        gochara
    )

    # Layer 4: Tajaka Sub-Year
    current_year = datetime.now().year
    tajaka = compute_solar_return(state["chart_digest"], current_year)
    tajaka_next = compute_solar_return(state["chart_digest"], current_year + 1)

    quarterly_timing = get_quarterly_windows(tajaka, state.get("prediction_topic"))

    # Layer 5: Degree Precision
    degree_factors = analyze_degree_precision(chart)

    # Layer 6: Shadbala Gate
    shadbala = compute_shadbala(chart)
    shadbala_gate = apply_shadbala_gate(shadbala, state.get("prediction_planets", []))

    # Combine all layers
    timing_windows = compute_combined_timing(
        dasha_timing,
        gochara_forecast,
        ashtakavarga_analysis,
        quarterly_timing,
        degree_factors,
        shadbala_gate
    )

    return {
        "timing_windows": timing_windows,
        "gochara": gochara,
        "tajaka": tajaka,
        "timing_analysis": {
            "layer1_dasha": dasha_timing,
            "layer2_gochara": gochara_forecast[:6],  # Next 6 months
            "layer3_ashtakavarga": ashtakavarga_analysis,
            "layer4_tajaka": quarterly_timing,
            "layer5_degrees": degree_factors,
            "layer6_shadbala": shadbala_gate
        },
        "messages": [{
            "type": "timing_complete",
            "primary_window": timing_windows[0] if timing_windows else None,
            "confidence": calculate_timing_confidence(timing_windows)
        }]
    }

def analyze_dasha_timing(active_dasha: dict, topic: str) -> dict:
    """Layer 1: Check if dasha lord is significator of predicted house."""

    maha = active_dasha.get("maha_dasha")
    antar = active_dasha.get("antar_dasha")

    # Check if dasha lords signify the topic
    topic_houses = TOPIC_HOUSES.get(topic, [])

    maha_signifies = check_planet_signification(maha, topic_houses)
    antar_signifies = check_planet_signification(antar, topic_houses)

    return {
        "maha_dasha": maha,
        "antar_dasha": antar,
        "maha_signifies_topic": maha_signifies,
        "antar_signifies_topic": antar_signifies,
        "dasha_alignment": "strong" if maha_signifies and antar_signifies else
                          "moderate" if maha_signifies or antar_signifies else "weak",
        "period": f"{active_dasha.get('antar_start')} to {active_dasha.get('antar_end')}"
    }

def analyze_ashtakavarga(ashtakavarga: dict, gochara: dict) -> dict:
    """Layer 3: Check bindu counts for transit houses."""

    results = {}
    for planet, data in gochara.items():
        house = data["house_from_moon"]
        bindus = ashtakavarga.get(f"house_{house}_bindus", 4)  # Default 4

        results[planet] = {
            "house": house,
            "bindus": bindus,
            "gate": "strongly_open" if bindus >= 6 else
                   "open" if bindus >= 4 else "blocked",
            "interpretation": f"{planet} transit {'supported' if bindus >= 4 else 'obstructed'} by {bindus} bindus"
        }

    return results

def apply_shadbala_gate(shadbala: dict, prediction_planets: List[str]) -> dict:
    """Layer 6: Apply Shadbala minimum threshold."""

    MINIMUMS = {
        'Sun': 1.0, 'Moon': 1.0, 'Mars': 1.0, 'Saturn': 1.0,
        'Mercury': 0.7, 'Jupiter': 0.7, 'Venus': 0.7
    }

    results = {}
    for planet in prediction_planets:
        if planet in shadbala:
            rupas = shadbala[planet].get("total_rupas", 1.0)
            minimum = MINIMUMS.get(planet, 0.7)

            results[planet] = {
                "rupas": rupas,
                "minimum": minimum,
                "adequate": rupas >= minimum,
                "modifier": 1.0 if rupas >= minimum else 0.6,
                "status": "adequate" if rupas >= minimum else "weak"
            }

    return results

def compute_combined_timing(
    dasha: dict, gochara: list, ashtakavarga: dict,
    quarterly: dict, degrees: dict, shadbala: dict
) -> List[dict]:
    """Combine all 6 layers into timing windows."""

    windows = []

    # Find triple-alignment periods (dasha + gochara + ashtakavarga)
    for month_data in gochara:
        month = month_data["month"]

        # Check if Jupiter or Saturn favorable AND not blocked
        jupiter_ok = ashtakavarga.get("Jupiter", {}).get("gate") != "blocked"
        saturn_ok = ashtakavarga.get("Saturn", {}).get("gate") != "blocked"

        if jupiter_ok and dasha["dasha_alignment"] in ["strong", "moderate"]:
            # Add quarterly refinement from Tajaka
            quarter = get_quarter_for_month(month)
            tajaka_support = quarterly.get(quarter, {}).get("favorable", False)

            confidence = calculate_window_confidence(
                dasha["dasha_alignment"],
                jupiter_ok,
                saturn_ok,
                tajaka_support,
                degrees,
                shadbala
            )

            windows.append({
                "period": month,
                "quarter": quarter,
                "confidence": confidence,
                "layers_aligned": count_aligned_layers(
                    dasha, jupiter_ok, saturn_ok, tajaka_support, shadbala
                ),
                "description": generate_timing_description(month, confidence)
            })

    # Sort by confidence
    windows.sort(key=lambda x: x["confidence"], reverse=True)

    return windows[:5]  # Top 5 windows

TOPIC_HOUSES = {
    "career": [10, 6, 2],
    "marriage": [7, 2, 11],
    "wealth": [2, 11, 5],
    "children": [5, 9],
    "health": [6, 8, 12],
    "travel": [9, 12, 3]
}
```

**Deliverables:**
- [ ] All 6 layers implemented
- [ ] Layers combined into timing windows
- [ ] Triple-alignment detection working
- [ ] Quarterly precision from Tajaka
- [ ] Shadbala gate applied to predictions

---

### Phase 2: Quality Check & Validation

#### Quality Checklist
- [ ] LangGraph compiles without errors
- [ ] LAGNA_VERIFY routes correctly to RECTIFYING on mismatch
- [ ] Prediction gate enforces all 3 conditions
- [ ] Pattern matching finds similar charts in < 500ms
- [ ] 6-layer timing produces reasonable windows
- [ ] State persists across WebSocket reconnections

#### Architecture Testing
```python
# tests/test_phase2.py

class TestStateMachine:
    @pytest.mark.asyncio
    async def test_lagna_mismatch_routes_to_rectify(self):
        state = SessionState(
            session_id="test",
            lagna_mismatch=True,
            lagna_confirmed=False
        )

        next_state = route_after_lagna_verify(state)
        assert next_state == "rectify"

    @pytest.mark.asyncio
    async def test_prediction_gate_all_conditions(self):
        # Missing trust
        state1 = SessionState(trust_score=50, reliability_multiplier=0.8,
                             events_confirmed=3, lagna_confirmed=True)
        assert route_after_validate(state1) == "continue"  # 50*0.8=40 < 65

        # Missing events
        state2 = SessionState(trust_score=90, reliability_multiplier=0.8,
                             events_confirmed=2, lagna_confirmed=True)
        assert route_after_validate(state2) == "continue"

        # All conditions met
        state3 = SessionState(trust_score=90, reliability_multiplier=0.8,
                             events_confirmed=3, lagna_confirmed=True)
        assert route_after_validate(state3) == "research"  # 90*0.8=72 >= 65

class TestPatternMatching:
    @pytest.mark.asyncio
    async def test_dual_vector_threshold(self):
        # Should only return profiles matching BOTH thresholds
        results = await pattern_matching_agent(test_state)

        for profile in results["research_brief"]["similar_profiles"]:
            assert profile["chart_sim"] >= 0.82
            assert profile["life_sim"] >= 0.75

class TestTimingEngine:
    def test_all_six_layers_present(self):
        result = timing_agent(test_state)
        analysis = result["timing_analysis"]

        assert "layer1_dasha" in analysis
        assert "layer2_gochara" in analysis
        assert "layer3_ashtakavarga" in analysis
        assert "layer4_tajaka" in analysis
        assert "layer5_degrees" in analysis
        assert "layer6_shadbala" in analysis
```

#### Review Criteria
| Criteria | Pass | Fail |
|----------|------|------|
| State machine valid transitions only | ✓ | Invalid transition allowed |
| LAGNA_VERIFY separate from Socratic | ✓ | Combined with validation |
| Prediction gate = 65% AND 3 events AND Lagna | ✓ | Any condition missing |
| Pattern matching < 500ms | ✓ | > 1s response |
| All 6 timing layers computed | ✓ | Missing layers |
| Integration test suite passes | ✓ | Any failures |

---

## PHASE 3: 6-Layer Timing Engine (Detailed)
**Duration:** 3 Weeks
**Goal:** Complete timing precision stack

### Task 3.1: Full Ashtakavarga Computation
**Duration:** 4 days

**Deliverables:**
- [ ] Compute bindus for all 7 planets in all 12 houses
- [ ] Sarvashtakavarga (total) computed
- [ ] Transit bindu gate (4+/6+/0-3) implemented
- [ ] Store in chart_digest

---

### Task 3.2: Full Shadbala Computation
**Duration:** 4 days

**Deliverables:**
- [ ] Sthana Bala (positional strength)
- [ ] Dig Bala (directional strength)
- [ ] Kala Bala (temporal strength)
- [ ] Cheshta Bala (motional strength)
- [ ] Naisargika Bala (natural strength)
- [ ] Drig Bala (aspectual strength)
- [ ] Total Rupas calculated

---

### Task 3.3: Degree-Level Precision
**Duration:** 3 days

**Deliverables:**
- [ ] Vargottama detection (+10 confidence)
- [ ] Pushkara degree detection (+10)
- [ ] Gandanta zones (-5)
- [ ] Combustion calculation (-8)
- [ ] Exact aspects (±1°) (+8)

---

### Task 3.4: Timing Window Combination
**Duration:** 4 days

**Deliverables:**
- [ ] Triple-alignment detection
- [ ] Confidence score per window
- [ ] Probability distribution over 5 years
- [ ] Primary/secondary window ranking

---

### Task 3.5: Integration with Prediction Agent
**Duration:** 3 days

**Deliverables:**
- [ ] Timing passed to Agent 8
- [ ] Three-part format includes timing
- [ ] Quarterly precision in predictions
- [ ] Timing confidence affects overall confidence

---

### Phase 3: Quality Check
- [ ] Timing matches manual calculation for test charts
- [ ] Shadbala within 0.1 Rupa of PyJHora
- [ ] Degree factors correctly applied
- [ ] Windows sorted by confidence
- [ ] All tests passing

---

## PHASE 4: Nadi Engine
**Duration:** 4 Weeks
**Goal:** Implement dual-vector similarity search

### Task 4.1: Chart Embedding Model (512-dim)
**Deliverables:**
- [ ] Feature extraction from chart_digest
- [ ] 512-dimensional vector generation
- [ ] Store in pgvector

### Task 4.2: Life Profile Embedding (256-dim)
**Deliverables:**
- [ ] Profile feature extraction
- [ ] 256-dimensional vector generation
- [ ] Auto-update on profile changes

### Task 4.3: Dual-Vector Search Implementation
**Deliverables:**
- [ ] Query both vectors simultaneously
- [ ] Both thresholds enforced (0.82 AND 0.75)
- [ ] Top 10 results returned

### Task 4.4: Famous Charts Database
**Deliverables:**
- [ ] 1000+ verified horoscopes imported
- [ ] Life events documented
- [ ] Embeddings computed

### Task 4.5: Outcome Aggregation
**Deliverables:**
- [ ] Extract outcomes from matches
- [ ] Generate evidence statements
- [ ] Confidence based on sample size

### Phase 4: Quality Check
- [ ] Similarity search < 500ms
- [ ] Both thresholds enforced
- [ ] Famous charts queryable
- [ ] Evidence statements accurate

---

## PHASE 5: Research & RAG
**Duration:** 3 Weeks

### Task 5.1: LlamaIndex Setup
### Task 5.2: Classical Texts Ingestion
### Task 5.3: Tavily Integration
### Task 5.4: Famous Charts Search
### Task 5.5: Research Brief Generation

### Phase 5: Quality Check
- [ ] RAG retrieves relevant shlokas
- [ ] Tavily returns web results
- [ ] Citations properly formatted

---

## PHASE 6: Self-Healing Loops
**Duration:** 4 Weeks

### Task 6.1: Celery + Redis Setup
### Task 6.2: Yoga Weight Drift (Weekly)
### Task 6.3: Birth Time Drift (Event-triggered)
### Task 6.4: Question Hit Rate (Continuous)
### Task 6.5: Ayanamsha A/B Calibration (Quarterly)

### Phase 6: Quality Check
- [ ] Celery tasks execute on schedule
- [ ] Yoga weights auto-update
- [ ] Low-performing questions retired

---

## PHASE 7: UX Completion
**Duration:** 4 Weeks

### Task 7.1: Family Constellation Map
### Task 7.2: Body Map Interaction
### Task 7.3: Enhanced Pattern Deck
### Task 7.4: Prediction Card Enhancements
### Task 7.5: Loading State Architecture

### Phase 7: Quality Check
- [ ] All 7 design patterns implemented
- [ ] Zero form fields
- [ ] AI observes first on every screen

---

## PHASE 8: Production Hardening
**Duration:** 4 Weeks

### Task 8.1: Error Handling & Fallbacks
### Task 8.2: Performance Optimization
### Task 8.3: Langfuse Observability
### Task 8.4: Security & GDPR Compliance
### Task 8.5: Load Testing & Scaling

### Phase 8: Quality Check
- [ ] All error paths tested
- [ ] Response time < 2s
- [ ] Privacy compliance verified

---

## Summary: Build Order

| Phase | Duration | Key Deliverable | Gate to Next |
|-------|----------|-----------------|--------------|
| **0** | 2 weeks | Foundation fixes | pgvector + ChartDigestFilter working |
| **1** | 4 weeks | D-9, Gochara, Tajaka | All computations match PyJHora |
| **2** | 4 weeks | LangGraph state machine | 10-state flow working |
| **3** | 3 weeks | 6-layer timing | Timing windows ranked |
| **4** | 4 weeks | Nadi dual-vector search | Similar charts found |
| **5** | 3 weeks | RAG + Research | Citations returned |
| **6** | 4 weeks | Self-healing loops | Auto-calibration running |
| **7** | 4 weeks | UX completion | All screens implemented |
| **8** | 4 weeks | Production ready | Load tested, secured |

**Total: 32 weeks to full blueprint implementation**

**Accelerated MVP (16 weeks):** Phases 0-3 + basic Phase 4 = 70% functionality
