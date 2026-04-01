# Unified Chat API

The unified conversational AI system that coordinates all Jyotish AI capabilities through a single endpoint.

## Architecture

This solves "The Conversation Problem" - agents now operate as an ensemble, not independently:

1. **Single Entry Point** - All queries go through `/api/chat`
2. **Parallel Data Gathering** - ML, Timing, Nadi, Rules, RAG gathered simultaneously
3. **Unified LLM Prompt** - Data Narrator synthesizes all sources into coherent response
4. **Session Memory** - Persistent conversation state across turns

## API Endpoints

### POST /api/chat

Main conversational endpoint.

**Request:**
```json
{
    "session_id": "optional - creates new if not provided",
    "message": "user's message",
    "chart_data": "optional - chart data if not already in session",
    "user_session_id": "optional - existing user session to load chart/trust from DB"
}
```

**Response:**
```json
{
    "session_id": "uuid",
    "response": "AI response text",
    "intent": "prediction|timing|research|comparison|declaration|feedback|general",
    "topic": "career|marriage|wealth|health|etc or null",
    "data_sources": ["deep_matrix_ml", "timing_engine", "verified_rules", "rag_knowledge"],
    "suggestions": ["follow-up suggestion 1", "suggestion 2"],
    "trust_score": 0-100,
    "turn_count": 5,
    "processing_time_ms": 450,
    "data_gather_time_ms": 200
}
```

### POST /api/chat/session

Create a new chat session.

**Request:**
```json
{
    "user_session_id": "optional - load chart from existing user"
}
```

**Response:**
```json
{
    "session_id": "new-uuid",
    "has_chart": true,
    "trust_score": 45,
    "created_at": "2024-01-15T10:30:00Z"
}
```

### GET /api/chat/session/{session_id}

Get session state.

**Response:**
```json
{
    "session_id": "uuid",
    "has_chart": true,
    "trust_score": 65,
    "turn_count": 8,
    "topics_discussed": ["career", "marriage"],
    "key_findings": ["Saturn in 10th brings delayed career success", ...],
    "suggested_followups": ["Explore timing for career change", ...],
    "confirmed_events": 3
}
```

### POST /api/chat/session/{session_id}/chart

Update chart data for session.

**Request:**
```json
{
    "chart_data": { "lagna": "Cancer", "planets": {...} }
}
```

### POST /api/chat/session/{session_id}/event

Add confirmed life event.

**Request:**
```json
{
    "event_type": "marriage",
    "year": 2018,
    "context": "arranged marriage"
}
```

### WebSocket /ws/chat

Streaming responses.

**Client sends:**
```json
{"session_id": "uuid", "message": "What are my career prospects?"}
```

**Server streams:**
```json
{"type": "token", "content": "Your"}
{"type": "token", "content": " career"}
...
{"type": "done", "session_id": "uuid", "trust_score": 65, "turn_count": 3}
```

## Data Sources Used

The unified chat gathers from all available systems:

1. **Deep Matrix ML** - Trained models (R² 0.62-0.92) for career/marriage/wealth/health/spiritual/longevity/family
2. **Timing Engine** - 6-layer dasha/transit/yoga timing analysis
3. **Nadi Search** - Similar famous chart comparisons
4. **Verified Rules** - 209 LLM-verified rules from BPHS
5. **RAG Knowledge** - PVR Narasimha Rao textbook principles
6. **Indicator Detection** - 11 event indicator patterns

## Intent Classification

The system automatically classifies intent:

- **PREDICTION** - "predict", "forecast", "future", "prospects"
- **TIMING** - "when", "timing", "period", "favorable"
- **RESEARCH** - "what is", "explain", "meaning"
- **COMPARISON** - "similar", "like", "famous"
- **FEEDBACK** - "yes", "no", "correct", "happened"
- **DECLARATION** - First turn or "observe" keyword
- **GENERAL** - Default

## Example Usage

```javascript
// Create session with user's existing chart
const session = await fetch('/api/chat/session', {
    method: 'POST',
    body: JSON.stringify({ user_session_id: existingSessionId })
});

// Start conversation
const response = await fetch('/api/chat', {
    method: 'POST',
    body: JSON.stringify({
        session_id: session.session_id,
        message: "What do you observe about my career?"
    })
});

// Response includes AI insight + follow-up suggestions
console.log(response.response);
console.log("Suggestions:", response.suggestions);

// Continue conversation
const followup = await fetch('/api/chat', {
    method: 'POST',
    body: JSON.stringify({
        session_id: session.session_id,
        message: "When is the best time for a career change?"
    })
});
```
