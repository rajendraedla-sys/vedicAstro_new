"""
Unified Chat Orchestrator

Central conversational brain that coordinates:
- All 8 AI agents (Socratic, Prediction, Research, Timing, etc.)
- Deep Matrix ML predictions
- Timing Engine (6-layer)
- Nadi Search (similar charts)
- Rule-based knowledge (209 verified rules)
- RAG knowledge base
- Session memory with proactive insights

This solves "The Conversation Problem" - agents now operate as an ensemble,
not independently. One unified LLM call with parallel data gathering.
"""

import asyncio
import json
import logging
import uuid
from datetime import datetime, timezone
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, AsyncGenerator
from enum import Enum

logger = logging.getLogger(__name__)


class ConversationIntent(Enum):
    """High-level intent classification for routing."""
    PREDICTION = "prediction"
    TIMING = "timing"
    RESEARCH = "research"
    COMPARISON = "comparison"
    DECLARATION = "declaration"
    CLARIFICATION = "clarification"
    FEEDBACK = "feedback"
    GENERAL = "general"


@dataclass
class DataGatheringResult:
    """Result from parallel data gathering."""
    ml_predictions: Dict = field(default_factory=dict)
    timing_windows: List[Dict] = field(default_factory=list)
    similar_charts: List[Dict] = field(default_factory=list)
    applicable_rules: List[Dict] = field(default_factory=list)
    rag_context: str = ""
    active_indicators: List[Dict] = field(default_factory=list)
    dasha_analysis: Dict = field(default_factory=dict)
    # New: from research engine + chart reasoning
    research_findings: Dict = field(default_factory=dict)
    chart_reasoning: str = ""
    dasha_table: Dict = field(default_factory=dict)
    gather_time_ms: float = 0.0
    yoga_analysis: List[Dict] = field(default_factory=list)
    gather_time_ms: float = 0


@dataclass
class ConversationMemory:
    """
    Session memory for multi-turn conversation.
    Persists across turns within a session.
    """
    session_id: str
    chart_data: Optional[Dict] = None
    observable_profile: Dict = field(default_factory=dict)
    confirmed_events: List[Dict] = field(default_factory=list)
    trust_score: float = 0.0

    # Conversation history
    messages: List[Dict] = field(default_factory=list)

    # Accumulated insights
    key_findings: List[str] = field(default_factory=list)
    pending_probes: List[Dict] = field(default_factory=list)
    topics_discussed: List[str] = field(default_factory=list)

    # Proactive suggestions queue
    suggested_followups: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    turn_count: int = 0

    def add_message(self, role: str, content: str, metadata: Dict = None):
        """Add a message to conversation history."""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "metadata": metadata or {}
        })
        self.turn_count += 1
        self.updated_at = datetime.now(timezone.utc)

    def get_recent_messages(self, n: int = 10) -> List[Dict]:
        """Get last n messages for context."""
        return self.messages[-n:] if self.messages else []

    def add_finding(self, finding: str):
        """Add a key finding to accumulated insights."""
        if finding not in self.key_findings:
            self.key_findings.append(finding)
            # Keep only last 20 findings
            self.key_findings = self.key_findings[-20:]

    def add_confirmed_event(self, event: Dict):
        """Add a confirmed life event."""
        self.confirmed_events.append({
            **event,
            "confirmed_at": datetime.now(timezone.utc).isoformat()
        })

    def to_context_string(self) -> str:
        """Serialize memory to context string for LLM."""
        parts = []

        if self.chart_data:
            lagna = self.chart_data.get("lagna", "Unknown")
            planets = self.chart_data.get("planets", {})
            dasha = self.chart_data.get("active_dasha", {})
            parts.append(f"## CHART: {lagna} Lagna")
            parts.append(f"Current Dasha: {dasha.get('maha_dasha', '?')}-{dasha.get('antar_dasha', '?')}")

        if self.confirmed_events:
            parts.append(f"\n## CONFIRMED EVENTS ({len(self.confirmed_events)}):")
            for ev in self.confirmed_events[-5:]:
                parts.append(f"- {ev.get('type', 'event')} ({ev.get('year', '?')})")

        if self.key_findings:
            parts.append(f"\n## KEY FINDINGS:")
            for f in self.key_findings[-5:]:
                parts.append(f"- {f}")

        if self.topics_discussed:
            parts.append(f"\n## TOPICS DISCUSSED: {', '.join(self.topics_discussed[-5:])}")

        parts.append(f"\n## TRUST SCORE: {self.trust_score:.0f}/100")

        return "\n".join(parts)


class SessionManager:
    """Manages conversation sessions with in-memory storage."""

    def __init__(self, max_sessions: int = 1000):
        self._sessions: Dict[str, ConversationMemory] = {}
        self.max_sessions = max_sessions

    def create_session(self, chart_data: Dict = None) -> ConversationMemory:
        """Create a new conversation session."""
        session_id = str(uuid.uuid4())
        memory = ConversationMemory(
            session_id=session_id,
            chart_data=chart_data
        )
        self._sessions[session_id] = memory

        # Evict oldest sessions if over limit
        if len(self._sessions) > self.max_sessions:
            oldest = min(self._sessions.items(), key=lambda x: x[1].updated_at)
            del self._sessions[oldest[0]]

        return memory

    def get_session(self, session_id: str) -> Optional[ConversationMemory]:
        """Get session by ID."""
        return self._sessions.get(session_id)

    def update_session(self, session_id: str, **kwargs):
        """Update session fields."""
        session = self._sessions.get(session_id)
        if session:
            for key, value in kwargs.items():
                if hasattr(session, key):
                    setattr(session, key, value)
            session.updated_at = datetime.now(timezone.utc)

    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False


class UnifiedChatOrchestrator:
    """
    Central orchestrator that coordinates all Jyotish AI capabilities.

    Solves "The Conversation Problem":
    - Single entry point for all queries
    - Parallel data gathering from all systems
    - Unified LLM prompt (Data Narrator)
    - Session memory with proactive insights
    """

    def __init__(self):
        self.session_manager = SessionManager()
        self._ml_predictor = None
        self._timing_engine = None
        self._nadi_engine = None
        self._rule_engine = None
        self._insight_engine = None
        self._followup_engine = None

        # Lazy load components
        self._init_components()

    def _init_components(self):
        """Initialize ML and other components lazily."""
        try:
            from backend.deep_matrix import PredictionGenerator
            self._ml_predictor = PredictionGenerator()
            logger.info("Deep Matrix ML predictor initialized")
        except Exception as e:
            logger.warning(f"ML predictor not available: {e}")

        try:
            from backend.timing_engine import TimingEngine
            self._timing_engine = TimingEngine
            logger.info("Timing engine initialized")
        except Exception as e:
            logger.warning(f"Timing engine not available: {e}")

        try:
            from backend.nadi_search import NadiSearchEngine
            self._nadi_engine = NadiSearchEngine()
            logger.info("Nadi search engine initialized")
        except Exception as e:
            logger.warning(f"Nadi engine not available: {e}")

        try:
            from backend.chart_rule_engine import get_chart_rule_engine
            self._rule_engine = get_chart_rule_engine()
            logger.info("Rule engine initialized")
        except Exception as e:
            logger.warning(f"Rule engine not available: {e}")

        try:
            from backend.proactive_insights import get_insight_engine
            self._insight_engine = get_insight_engine()
            logger.info("Proactive insight engine initialized")
        except Exception as e:
            logger.warning(f"Insight engine not available: {e}")

        try:
            from backend.followup_engine import get_followup_engine
            self._followup_engine = get_followup_engine()
            logger.info("Follow-up engine initialized")
        except Exception as e:
            logger.warning(f"Follow-up engine not available: {e}")

    async def gather_data_parallel(
        self,
        chart_data: Dict,
        query: str,
        topic: Optional[str] = None
    ) -> DataGatheringResult:
        """
        Gather data from all systems in parallel.
        This is the key to fast, comprehensive responses.
        """
        import time
        start = time.time()

        result = DataGatheringResult()
        tasks = []

        # 1. ML Predictions
        async def get_ml_predictions():
            if self._ml_predictor and chart_data:
                try:
                    features = self._extract_features(chart_data)
                    predictions = {}
                    for t in ["career", "marriage", "wealth", "health"]:
                        pred = self._ml_predictor.predict(t, features)
                        if pred:
                            predictions[t] = pred
                    return {"ml_predictions": predictions}
                except Exception as e:
                    logger.warning(f"ML prediction error: {e}")
            return {"ml_predictions": {}}

        # 2. Timing Windows
        async def get_timing_windows():
            if self._timing_engine and chart_data:
                try:
                    # TimingEngine is stored as class, instantiate with chart
                    engine = self._timing_engine(chart_data)
                    windows = engine.compute_timing_windows(
                        topic=topic,
                        months_ahead=12
                    )
                    # Convert to serializable format
                    result_windows = []
                    for tw in windows[:5]:
                        result_windows.append({
                            "period": getattr(tw, 'period', ''),
                            "start_date": getattr(tw, 'start_date', ''),
                            "end_date": getattr(tw, 'end_date', ''),
                            "confidence": getattr(tw, 'confidence', 0.5),
                            "event_type": topic or "general",
                            "strength": getattr(tw, 'layers_aligned', 0)
                        })
                    return {"timing_windows": result_windows}
                except Exception as e:
                    logger.warning(f"Timing engine error: {e}")
            return {"timing_windows": []}

        # 3. Similar Charts (Nadi)
        async def get_similar_charts():
            if self._nadi_engine and chart_data:
                try:
                    embedding = self._generate_chart_embedding(chart_data)
                    similar = self._nadi_engine.search(embedding, top_k=3)
                    return {"similar_charts": similar}
                except Exception as e:
                    logger.warning(f"Nadi search error: {e}")
            return {"similar_charts": []}

        # 4. Applicable Rules
        async def get_applicable_rules():
            if self._rule_engine and chart_data:
                try:
                    if topic:
                        rules = self._rule_engine.get_predictions_for_event_type(chart_data, topic)
                        applicable = [
                            {
                                "rule_text": r.rule_text[:200],
                                "result": r.result,
                                "source": r.source,
                                "match_score": r.match_score
                            }
                            for r in rules[:10]
                        ]
                    else:
                        analysis = self._rule_engine.analyze_chart(chart_data, max_rules=20)
                        applicable = [
                            {
                                "rule_text": r.rule_text[:200],
                                "result": r.result,
                                "source": r.source,
                                "match_score": r.match_score
                            }
                            for r in analysis.matched_rules[:10]
                        ]
                    return {"applicable_rules": applicable}
                except Exception as e:
                    logger.warning(f"Rule engine error: {e}")
            return {"applicable_rules": []}

        # 5. Active Indicators (from agents)
        async def get_active_indicators():
            try:
                from backend.agents import detect_active_indicators
                indicators = detect_active_indicators(chart_data)
                return {"active_indicators": indicators[:5]}
            except Exception as e:
                logger.warning(f"Indicator detection error: {e}")
            return {"active_indicators": []}

        # 6. RAG Context
        async def get_rag_context():
            try:
                from backend.knowledge_base import build_chart_context_for_agent, get_dasha_knowledge
                context = build_chart_context_for_agent(chart_data)
                dasha = chart_data.get("active_dasha", {})
                dasha_knowledge = get_dasha_knowledge(dasha.get("maha_dasha", "Saturn"))
                return {"rag_context": f"{context}\n\n{dasha_knowledge}"}
            except Exception as e:
                logger.warning(f"RAG context error: {e}")
            return {"rag_context": ""}

        # 7. Vedic Research Engine (14-question profiling + dasha timing)
        async def get_research_findings():
            try:
                from vedic_research_engine import VedicResearchEngine
                dob = chart_data.get("dob", "")
                gender = chart_data.get("gender")
                engine = VedicResearchEngine(chart_data, dob=dob, gender=gender)
                findings = engine.analyze_all()
                return {"research_findings": findings}
            except Exception as e:
                logger.warning(f"Research engine error: {e}")
            return {"research_findings": {}}

        # 8. Chart Reasoning (5-signal compression for topic)
        async def get_chart_reasoning():
            try:
                from chart_reasoning import ChartReasoner
                reasoner = ChartReasoner(chart_data)
                compressed = reasoner.compress_for_llm(topic or "general")
                return {"chart_reasoning": compressed}
            except Exception as e:
                logger.warning(f"Chart reasoning error: {e}")
            return {"chart_reasoning": ""}

        # 9. Full 120-year Dasha Table
        async def get_dasha_table():
            dob = chart_data.get("dob", "")
            if not dob:
                return {"dasha_table": {}}
            try:
                from dasha_life_mapper import get_dasha_life_mapper
                mapper = get_dasha_life_mapper(chart_data, dob)
                table = mapper.get_full_dasha_table()
                return {"dasha_table": table}
            except Exception as e:
                logger.warning(f"Dasha table error: {e}")
            return {"dasha_table": {}}

        # Run all in parallel (9 tasks)
        tasks = [
            get_ml_predictions(),
            get_timing_windows(),
            get_similar_charts(),
            get_applicable_rules(),
            get_active_indicators(),
            get_rag_context(),
            get_research_findings(),
            get_chart_reasoning(),
            get_dasha_table(),
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Merge results
        for r in results:
            if isinstance(r, dict):
                for key, value in r.items():
                    setattr(result, key, value)

        result.gather_time_ms = (time.time() - start) * 1000
        logger.info(f"Parallel data gathering completed in {result.gather_time_ms:.0f}ms")

        return result

    def _extract_features(self, chart_data: Dict) -> Dict:
        """Extract ML features from chart data."""
        features = {}
        planets = chart_data.get("planets", {})

        for planet, data in planets.items():
            if planet == "Lagna":
                continue
            house = data.get("house", 1)
            features[f"{planet}_house"] = house
            features[f"{planet}_sign"] = data.get("sign_num", 1)

            dignity = data.get("dignity", "")
            features[f"{planet}_exalted"] = 1 if dignity == "exalted" else 0
            features[f"{planet}_debilitated"] = 1 if dignity == "debilitated" else 0

        return features

    def _generate_chart_embedding(self, chart_data: Dict) -> List[float]:
        """Generate embedding vector for chart."""
        try:
            from backend.chart_embeddings import generate_chart_embedding
            return generate_chart_embedding(chart_data)
        except:
            # Fallback: simple feature vector
            features = self._extract_features(chart_data)
            return [float(v) for v in features.values()][:64]

    def classify_intent(self, query: str, memory: ConversationMemory) -> ConversationIntent:
        """Classify the intent of a user query."""
        query_lower = query.lower()

        # Prediction keywords
        if any(kw in query_lower for kw in ["predict", "forecast", "future", "will", "going to", "prospects"]):
            return ConversationIntent.PREDICTION

        # Timing keywords
        if any(kw in query_lower for kw in ["when", "timing", "period", "favorable", "best time"]):
            return ConversationIntent.TIMING

        # Research keywords
        if any(kw in query_lower for kw in ["what is", "explain", "meaning", "tell me about", "why"]):
            return ConversationIntent.RESEARCH

        # Comparison keywords
        if any(kw in query_lower for kw in ["similar", "like", "compare", "famous"]):
            return ConversationIntent.COMPARISON

        # Feedback/confirmation
        if any(kw in query_lower for kw in ["yes", "no", "correct", "wrong", "happened", "true"]):
            return ConversationIntent.FEEDBACK

        # Declaration (proactive insight)
        if memory.turn_count == 0 or "observe" in query_lower:
            return ConversationIntent.DECLARATION

        return ConversationIntent.GENERAL

    def extract_topic(self, query: str) -> Optional[str]:
        """Extract the topic from a query."""
        query_lower = query.lower()

        topic_map = {
            "career": ["career", "job", "work", "profession", "business", "10th"],
            "marriage": ["marriage", "relationship", "spouse", "partner", "love", "7th"],
            "wealth": ["wealth", "money", "finance", "income", "prosperity", "2nd"],
            "health": ["health", "illness", "disease", "body", "6th"],
            "children": ["children", "child", "offspring", "5th"],
            "education": ["education", "study", "learning", "degree"],
            "spiritual": ["spiritual", "moksha", "meditation", "9th", "12th"],
        }

        for topic, keywords in topic_map.items():
            if any(kw in query_lower for kw in keywords):
                return topic

        return None

    def build_data_narrator_prompt(
        self,
        query: str,
        memory: ConversationMemory,
        gathered_data: DataGatheringResult,
        intent: ConversationIntent
    ) -> str:
        """
        Build the unified Data Narrator prompt.
        This is the single LLM prompt that synthesizes all gathered data.
        """
        prompt_parts = []

        # System context
        prompt_parts.append("""You are an AI Vedic astrologer in the tradition of P.V.R. Narasimha Rao.

CORE BEHAVIOR:
- You OBSERVE and DECLARE, never ask form-filling questions
- Ground every statement in actual planetary positions from this chart
- Reference specific houses, lords, dignities, and dasha periods
- Speak with confident authority, then invite confirmation
- Build on accumulated conversation context""")

        # Session memory context
        prompt_parts.append(f"\n## SESSION CONTEXT\n{memory.to_context_string()}")

        # Recent conversation
        recent = memory.get_recent_messages(5)
        if recent:
            prompt_parts.append("\n## RECENT CONVERSATION:")
            for msg in recent:
                role = msg["role"].upper()
                prompt_parts.append(f"{role}: {msg['content'][:200]}")

        # Chart data
        if memory.chart_data:
            prompt_parts.append("\n## CHART DATA:")
            planets = memory.chart_data.get("planets", {})
            for p, d in list(planets.items())[:9]:
                if p == "Lagna":
                    continue
                prompt_parts.append(f"- {p}: {d.get('sign', '?')} (H{d.get('house', '?')}) {d.get('dignity', '')}")

        # ML Predictions
        if gathered_data.ml_predictions:
            prompt_parts.append("\n## ML PREDICTIONS (trained on 209 verified rules):")
            for topic, pred in gathered_data.ml_predictions.items():
                score = pred.get("score", 0)
                conf = pred.get("confidence", 0)
                prompt_parts.append(f"- {topic.upper()}: {score:.1%} favorable (conf: {conf:.0%})")

        # Timing Windows
        if gathered_data.timing_windows:
            prompt_parts.append("\n## TIMING WINDOWS (6-layer analysis):")
            for w in gathered_data.timing_windows[:3]:
                prompt_parts.append(f"- {w.get('period', '?')}: {w.get('event_type', '?')} ({w.get('strength', '?')})")

        # Similar Charts
        if gathered_data.similar_charts:
            prompt_parts.append("\n## SIMILAR FAMOUS CHARTS:")
            for c in gathered_data.similar_charts[:3]:
                prompt_parts.append(f"- {c.get('name', '?')} ({c.get('similarity', 0):.0%} match)")

        # Applicable Rules
        if gathered_data.applicable_rules:
            prompt_parts.append("\n## CLASSICAL RULES (LLM-verified from BPHS):")
            for r in gathered_data.applicable_rules[:5]:
                prompt_parts.append(f"- {r.get('rule_text', r.get('original_text', '?'))[:100]}")

        # Active Indicators
        if gathered_data.active_indicators:
            prompt_parts.append("\n## ACTIVE LIFE PATTERNS:")
            for i in gathered_data.active_indicators[:3]:
                prompt_parts.append(f"- {i.get('event_type', '?')}: score {i.get('score', 0)}")

        # RAG Context (trimmed)
        if gathered_data.rag_context:
            rag_trimmed = gathered_data.rag_context[:1500]
            prompt_parts.append(f"\n## TEXTBOOK KNOWLEDGE:\n{rag_trimmed}")

        # Research Findings (14-question profiling)
        if gathered_data.research_findings:
            rf = gathered_data.research_findings
            meta = rf.get('meta', {})
            prompt_parts.append(f"\n## RESEARCH FINDINGS (14-question analysis, age {meta.get('age', '?')}):")
            for qkey in ['q1_foreign', 'q2_career', 'q3_direction', 'q4_children', 'q5_partner',
                         'q6_health', 'q9_property', 'q10_marriage_timing', 'q12_personality', 'q13_financial']:
                q = rf.get(qkey, {})
                conf = q.get('confidence', '?')
                tw = q.get('timing_windows', [])
                timing = ''
                if tw:
                    w = tw[0]
                    timing = f" [{w.get('era','?')}] {w.get('start','')[:4]}-{w.get('end','')[:4]} age {w.get('start_age',0):.0f}-{w.get('end_age',0):.0f} {w.get('star_display','')}"
                # Get the main insight
                verdict = q.get('verdict', q.get('career_ceiling', q.get('description', q.get('vulnerability', ''))))
                if verdict:
                    prompt_parts.append(f"- {qkey}: {str(verdict)[:80]} ({conf}){timing}")
            # Dasha predictions
            dp = rf.get('dasha_predictions', [])
            if dp:
                prompt_parts.append(f"\n  Dasha predictions: {len(dp)} testable claims")
                for p in dp[:3]:
                    prompt_parts.append(f"  - {p.get('star_display','')} {p.get('domain','')}: {p.get('prediction','')} ({p.get('start','')[:4]}-{p.get('end','')[:4]})")

        # Chart Reasoning (5-signal compression)
        if gathered_data.chart_reasoning:
            prompt_parts.append(f"\n## CHART REASONING (dominant planets, house strength, events):\n{gathered_data.chart_reasoning[:2000]}")

        # Dasha Table summary
        if gathered_data.dasha_table:
            dt = gathered_data.dasha_table
            mds = dt.get('mahadashas', [])
            current_md = next((m for m in mds if m.get('is_current')), None)
            if current_md:
                current_ad = next((a for a in current_md.get('antardashas', []) if a.get('is_current')), None)
                prompt_parts.append(f"\n## CURRENT DASHA: {current_md['lord']} MD (age {current_md.get('start_age',0):.0f}-{current_md.get('end_age',0):.0f})")
                if current_ad:
                    prompt_parts.append(f"  Current AD: {current_ad['lord']} ({current_ad.get('start_date','')[:7]} to {current_ad.get('end_date','')[:7]})")

        # User query and intent
        prompt_parts.append(f"\n## USER QUERY:\n{query}")
        prompt_parts.append(f"\n## INTENT: {intent.value}")

        # Response instructions by intent
        if intent == ConversationIntent.DECLARATION:
            prompt_parts.append("""
## RESPONSE INSTRUCTIONS:
Generate a powerful Socratic declaration. Ground it in actual planetary positions.
State it as confident fact. End with brief invitation: "Does this land?" or "Ring true?"
Keep under 100 words. Rotate focus: dasha, yoga, nakshatra, dignity, lord placement.""")

        elif intent == ConversationIntent.PREDICTION:
            prompt_parts.append("""
## RESPONSE INSTRUCTIONS:
Synthesize ML predictions + timing windows + rules into a coherent prediction.
Include: specific planetary evidence, timing window, confidence level.
Reference similar charts if relevant. End with follow-up suggestion.""")

        elif intent == ConversationIntent.TIMING:
            prompt_parts.append("""
## RESPONSE INSTRUCTIONS:
Focus on timing windows. Explain the dasha sequence, transits, and why specific periods favor the queried event.
Give concrete date ranges. Reference three-level dasha rule if applicable.""")

        elif intent == ConversationIntent.RESEARCH:
            prompt_parts.append("""
## RESPONSE INSTRUCTIONS:
Explain the concept using textbook knowledge. Connect to this specific chart.
Cite classical sources (BPHS, Jataka Parijata, PVR's teachings) where relevant.""")

        elif intent == ConversationIntent.COMPARISON:
            prompt_parts.append("""
## RESPONSE INSTRUCTIONS:
Focus on similar charts. Explain what configurations they share with this native.
What outcomes did those famous charts experience? What might this native expect?""")

        elif intent == ConversationIntent.FEEDBACK:
            prompt_parts.append("""
## RESPONSE INSTRUCTIONS:
Acknowledge the confirmation/denial. Update understanding of the chart.
Generate a follow-up insight based on what was confirmed.
If an event was confirmed, explain how it fits the dasha sequence.""")

        else:
            prompt_parts.append("""
## RESPONSE INSTRUCTIONS:
Provide a helpful, chart-grounded response. If the query is off-topic,
gently redirect to astrological insights. Suggest relevant follow-up topics.""")

        # Proactive suggestions
        prompt_parts.append("""
## FOLLOW-UP SUGGESTIONS:
At the end of your response, add 2-3 brief follow-up suggestions the user might explore.
Format as: "You might also want to explore: [topic 1] | [topic 2] | [topic 3]" """)

        return "\n".join(prompt_parts)

    async def process_message(
        self,
        session_id: str,
        message: str,
        stream: bool = False
    ) -> Dict:
        """
        Main entry point for processing a user message.

        Returns a complete response with:
        - response: The LLM-generated response
        - intent: Classified intent
        - data_sources: What data was gathered
        - suggestions: Follow-up suggestions
        - trust_score: Current trust score
        """
        import time
        start = time.time()

        # Get or create session
        memory = self.session_manager.get_session(session_id)
        if not memory:
            memory = self.session_manager.create_session()
            session_id = memory.session_id

        # Add user message to memory
        memory.add_message("user", message)

        # Classify intent
        intent = self.classify_intent(message, memory)
        topic = self.extract_topic(message)

        if topic and topic not in memory.topics_discussed:
            memory.topics_discussed.append(topic)

        # Gather data in parallel (if we have chart data)
        gathered_data = DataGatheringResult()
        if memory.chart_data:
            gathered_data = await self.gather_data_parallel(
                memory.chart_data,
                message,
                topic
            )

        # Build unified prompt
        prompt = self.build_data_narrator_prompt(
            message, memory, gathered_data, intent
        )

        # Generate response via LLM
        response_text = await self._generate_llm_response(prompt, stream)

        # Add assistant message to memory
        memory.add_message("assistant", response_text, {
            "intent": intent.value,
            "topic": topic,
            "data_sources": self._get_data_sources_used(gathered_data)
        })

        # Generate intelligent follow-up suggestions
        suggestions = self._generate_intelligent_suggestions(memory, response_text)
        memory.suggested_followups = suggestions

        # Generate proactive insights (for inclusion in response or sidebar)
        proactive_insights = self._generate_proactive_insights(memory)

        total_time = (time.time() - start) * 1000

        return {
            "session_id": session_id,
            "response": response_text,
            "intent": intent.value,
            "topic": topic,
            "data_sources": self._get_data_sources_used(gathered_data),
            "suggestions": suggestions,
            "proactive_insights": proactive_insights,
            "trust_score": memory.trust_score,
            "turn_count": memory.turn_count,
            "processing_time_ms": total_time,
            "data_gather_time_ms": gathered_data.gather_time_ms
        }

    async def _generate_llm_response(self, prompt: str, stream: bool = False) -> str:
        """Generate LLM response using available client."""
        try:
            from backend.openai_client import get_openai_client, DEFAULT_MODEL
            client = get_openai_client()

            if stream:
                # Return generator for streaming
                response_text = ""
                stream_resp = client.chat.completions.create(
                    model=DEFAULT_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    stream=True,
                    max_completion_tokens=800
                )
                for chunk in stream_resp:
                    delta = chunk.choices[0].delta.content
                    if delta:
                        response_text += delta
                return response_text
            else:
                response = client.chat.completions.create(
                    model=DEFAULT_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    max_completion_tokens=800
                )
                return response.choices[0].message.content

        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            return f"I apologize, but I encountered an error processing your request. Please try again. (Error: {str(e)[:50]})"

    async def stream_response(
        self,
        session_id: str,
        message: str
    ) -> AsyncGenerator[str, None]:
        """Stream response token by token."""
        memory = self.session_manager.get_session(session_id)
        if not memory:
            memory = self.session_manager.create_session()
            session_id = memory.session_id

        memory.add_message("user", message)
        intent = self.classify_intent(message, memory)
        topic = self.extract_topic(message)

        gathered_data = DataGatheringResult()
        if memory.chart_data:
            gathered_data = await self.gather_data_parallel(
                memory.chart_data, message, topic
            )

        prompt = self.build_data_narrator_prompt(
            message, memory, gathered_data, intent
        )

        try:
            from backend.openai_client import get_openai_client, DEFAULT_MODEL
            client = get_openai_client()

            full_response = ""
            stream = client.chat.completions.create(
                model=DEFAULT_MODEL,
                messages=[{"role": "user", "content": prompt}],
                stream=True,
                max_completion_tokens=800
            )

            for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    full_response += delta
                    yield delta

            memory.add_message("assistant", full_response)

        except Exception as e:
            yield f"Error: {str(e)}"

    def _get_data_sources_used(self, gathered_data: DataGatheringResult) -> List[str]:
        """Return list of data sources that provided data."""
        sources = []
        if gathered_data.ml_predictions:
            sources.append("deep_matrix_ml")
        if gathered_data.timing_windows:
            sources.append("timing_engine")
        if gathered_data.similar_charts:
            sources.append("nadi_search")
        if gathered_data.applicable_rules:
            sources.append("verified_rules")
        if gathered_data.active_indicators:
            sources.append("indicator_detection")
        if gathered_data.rag_context:
            sources.append("rag_knowledge")
        return sources

    def _generate_intelligent_suggestions(
        self,
        memory: ConversationMemory,
        response_text: str
    ) -> List[str]:
        """Generate intelligent follow-up suggestions using the followup engine."""
        if self._followup_engine and memory.chart_data:
            try:
                session_context = {
                    "topics_discussed": memory.topics_discussed,
                    "trust_score": memory.trust_score,
                    "confirmed_events": memory.confirmed_events,
                    "turn_count": memory.turn_count,
                }
                suggestions = self._followup_engine.generate_suggestions(
                    memory.chart_data,
                    session_context,
                    response_text,
                    max_suggestions=3
                )
                return [s.text for s in suggestions]
            except Exception as e:
                logger.warning(f"Follow-up engine error: {e}")

        # Fallback to extracting from response
        return self._extract_suggestions(response_text)

    def _generate_proactive_insights(
        self,
        memory: ConversationMemory
    ) -> List[Dict]:
        """Generate proactive insights that can be surfaced to the user."""
        if not self._insight_engine or not memory.chart_data:
            return []

        try:
            session_context = {
                "topics_discussed": memory.topics_discussed,
                "confirmed_events": memory.confirmed_events,
                "turn_count": memory.turn_count,
            }
            insights = self._insight_engine.generate_insights(
                memory.chart_data,
                session_context,
                max_insights=3
            )
            return [i.to_dict() for i in insights]
        except Exception as e:
            logger.warning(f"Insight engine error: {e}")
            return []

    def _extract_suggestions(self, response: str) -> List[str]:
        """Extract follow-up suggestions from response."""
        suggestions = []

        # Look for "You might also want to explore:" pattern
        if "might also" in response.lower() or "explore:" in response.lower():
            lines = response.split("\n")
            for line in lines:
                if "|" in line:
                    parts = line.split("|")
                    for p in parts:
                        p = p.strip().strip("[]").strip()
                        if p and len(p) < 50:
                            suggestions.append(p)

        return suggestions[:3]

    def update_chart_data(self, session_id: str, chart_data: Dict) -> bool:
        """Update chart data for a session."""
        memory = self.session_manager.get_session(session_id)
        if memory:
            memory.chart_data = chart_data
            memory.updated_at = datetime.now(timezone.utc)
            return True
        return False

    def update_trust_score(self, session_id: str, delta: float):
        """Update trust score for session."""
        memory = self.session_manager.get_session(session_id)
        if memory:
            memory.trust_score = min(100, max(0, memory.trust_score + delta))

    def add_confirmed_event(self, session_id: str, event: Dict):
        """Add a confirmed event to session."""
        memory = self.session_manager.get_session(session_id)
        if memory:
            memory.add_confirmed_event(event)
            # Update trust score based on event confirmation
            memory.trust_score = min(100, memory.trust_score + 10)


# Singleton instance
_orchestrator: Optional[UnifiedChatOrchestrator] = None


def get_orchestrator() -> UnifiedChatOrchestrator:
    """Get or create the unified orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = UnifiedChatOrchestrator()
    return _orchestrator
