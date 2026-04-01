"""
Research Integration Module

Connects famous charts database with research capabilities:
- Cross-references query charts with famous charts
- Combines RAG results with pattern evidence
- Integrates web search for contemporary interpretations
- Generates comprehensive research context

This module bridges Phase 4 (Nadi Engine) with Phase 5 (Research & RAG).
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .famous_charts import FamousChartsDatabase, FamousChart
from .rag_pipeline import JyotishRAGPipeline, RAGResult
from .tavily_search import TavilySearchClient, WebSearchResponse
from .classical_texts import ClassicalTextsKB
from .outcome_aggregator import OutcomeAggregator, PredictionEvidence


@dataclass
class ResearchContext:
    """Combined research context from multiple sources."""
    query: str
    topic: str
    classical_references: List[Dict]
    famous_chart_matches: List[Dict]
    web_references: List[Dict]
    pattern_evidence: Optional[PredictionEvidence]
    synthesis: Optional[str]
    confidence: float
    sources_count: int


@dataclass
class ChartComparison:
    """Comparison between query chart and a famous chart."""
    famous_chart_id: str
    famous_chart_name: str
    similarities: List[str]
    differences: List[str]
    relevant_outcomes: List[str]
    relevance_score: float


class ResearchIntegration:
    """
    Integrates research capabilities with famous charts database.

    Provides:
    - Cross-referencing with famous charts
    - Combined classical + web research
    - Pattern-based evidence compilation
    """

    def __init__(
        self,
        knowledge_base_path: Optional[str] = None,
        tavily_api_key: Optional[str] = None
    ):
        """
        Initialize research integration.

        Args:
            knowledge_base_path: Path to knowledge base documents
            tavily_api_key: Tavily API key for web search
        """
        self.famous_charts_db = FamousChartsDatabase()
        self.classical_kb = ClassicalTextsKB()
        self.rag_pipeline = JyotishRAGPipeline(knowledge_base_path)
        self.web_search = TavilySearchClient(tavily_api_key)
        self.outcome_aggregator = OutcomeAggregator()

    def research_topic(
        self,
        topic: str,
        chart_context: Optional[Dict] = None,
        include_web: bool = True
    ) -> ResearchContext:
        """
        Research a topic using all available sources.

        Args:
            topic: Research topic (career, marriage, health, etc.)
            chart_context: Optional chart data for context
            include_web: Whether to include web search

        Returns:
            ResearchContext with combined research
        """
        # Build query from topic and context
        query = self._build_query(topic, chart_context)

        # Gather classical references
        classical_refs = self._get_classical_references(topic, chart_context)

        # Find matching famous charts
        famous_matches = self._find_famous_chart_matches(topic, chart_context)

        # Web search if enabled
        web_refs = []
        if include_web and self.web_search.is_available():
            web_response = self.web_search.search(query, topic=topic)
            web_refs = self._process_web_results(web_response)

        # Get pattern evidence from famous charts
        pattern_evidence = None
        if famous_matches:
            profiles = self._convert_matches_to_profiles(famous_matches)
            pattern_evidence = self.outcome_aggregator.aggregate_outcomes(
                profiles, topic
            )

        # Synthesize findings
        synthesis = self._synthesize_research(
            classical_refs, famous_matches, web_refs, pattern_evidence
        )

        # Calculate confidence
        confidence = self._calculate_confidence(
            len(classical_refs), len(famous_matches), len(web_refs)
        )

        return ResearchContext(
            query=query,
            topic=topic,
            classical_references=classical_refs,
            famous_chart_matches=famous_matches,
            web_references=web_refs,
            pattern_evidence=pattern_evidence,
            synthesis=synthesis,
            confidence=confidence,
            sources_count=len(classical_refs) + len(famous_matches) + len(web_refs)
        )

    def _build_query(self, topic: str, chart_context: Optional[Dict]) -> str:
        """Build research query from topic and context."""
        parts = [topic, "vedic astrology", "interpretation"]

        if chart_context:
            if "lagna" in chart_context:
                parts.append(chart_context["lagna"])
            if "dasha" in chart_context:
                parts.append(f"{chart_context['dasha']} dasha")
            if "transit" in chart_context:
                parts.append(f"{chart_context['transit']} transit")

        return " ".join(parts)

    def _get_classical_references(
        self,
        topic: str,
        chart_context: Optional[Dict]
    ) -> List[Dict]:
        """Get classical text references for topic."""
        references = []

        # Search classical KB
        results = self.classical_kb.search_by_keyword(topic)
        for item in results[:5]:
            references.append({
                "source": item.get("source", "Classical Text"),
                "content": item.get("description", item.get("interpretation", "")),
                "relevance": "classical"
            })

        # Add context-specific references
        if chart_context:
            # Yoga references
            yogas = chart_context.get("yogas", [])
            for yoga in yogas[:3]:
                yoga_info = self.classical_kb.get_yoga(yoga.get("name", ""))
                if yoga_info:
                    references.append({
                        "source": f"Yoga: {yoga_info['name']}",
                        "content": yoga_info.get("interpretation", ""),
                        "relevance": "yoga"
                    })

            # Nakshatra reference
            nakshatra = chart_context.get("nakshatra")
            if nakshatra:
                nak_info = self.classical_kb.get_nakshatra(nakshatra)
                if nak_info:
                    references.append({
                        "source": f"Nakshatra: {nak_info['name']}",
                        "content": f"{nak_info.get('nature', '')} - {nak_info.get('interpretation', '')}",
                        "relevance": "nakshatra"
                    })

        return references

    def _find_famous_chart_matches(
        self,
        topic: str,
        chart_context: Optional[Dict]
    ) -> List[Dict]:
        """Find famous charts relevant to the topic and context."""
        matches = []

        # Topic to category mapping
        topic_categories = {
            "career": ["political_leader", "business_leader", "scientist", "artist"],
            "wealth": ["business_leader", "entrepreneur"],
            "fame": ["actor", "musician", "sports_star"],
            "spiritual": ["spiritual_leader", "philosopher"],
            "science": ["scientist", "inventor"],
            "art": ["artist", "musician", "writer"],
            "sports": ["sports_star"],
            "leadership": ["political_leader", "military_leader"]
        }

        relevant_categories = topic_categories.get(topic, [])

        # Get charts by relevant categories
        for category in relevant_categories:
            charts = self.famous_charts_db.get_by_category(category)
            for chart in charts:
                match_info = self._analyze_chart_relevance(chart, topic, chart_context)
                if match_info["relevance_score"] > 0.3:
                    matches.append(match_info)

        # If context has lagna, also search by lagna
        if chart_context and "lagna" in chart_context:
            lagna_charts = self.famous_charts_db.get_by_lagna(chart_context["lagna"])
            for chart in lagna_charts:
                # Avoid duplicates
                if not any(m["id"] == chart.id for m in matches):
                    match_info = self._analyze_chart_relevance(chart, topic, chart_context)
                    if match_info["relevance_score"] > 0.2:
                        matches.append(match_info)

        # Sort by relevance
        matches.sort(key=lambda x: x["relevance_score"], reverse=True)

        return matches[:10]  # Top 10 matches

    def _analyze_chart_relevance(
        self,
        chart: FamousChart,
        topic: str,
        chart_context: Optional[Dict]
    ) -> Dict:
        """Analyze how relevant a famous chart is to the query."""
        relevance_score = 0.0
        similarities = []
        differences = []
        relevant_outcomes = []

        # Base score for topic relevance
        topic_outcomes = chart.outcomes.get(topic, {})
        if topic_outcomes:
            relevance_score += 0.3
            if isinstance(topic_outcomes, dict):
                relevant_outcomes.extend(
                    f"{k}: {v}" for k, v in topic_outcomes.items()
                )
            else:
                relevant_outcomes.append(str(topic_outcomes))

        # Context matching
        if chart_context:
            # Lagna match
            if chart.chart_data.get("lagna") == chart_context.get("lagna"):
                relevance_score += 0.2
                similarities.append(f"Same Lagna: {chart_context.get('lagna')}")

            # Yoga matches
            chart_yogas = {y["name"] for y in chart.chart_data.get("yogas", [])}
            context_yogas = {y.get("name") for y in chart_context.get("yogas", [])}
            common_yogas = chart_yogas & context_yogas
            if common_yogas:
                relevance_score += 0.15 * len(common_yogas)
                similarities.append(f"Common Yogas: {', '.join(common_yogas)}")

            # Planet position similarities
            for planet in ["Sun", "Moon", "Mars", "Jupiter", "Saturn"]:
                chart_pos = chart.chart_data.get("planets", {}).get(planet, {})
                context_pos = chart_context.get("planets", {}).get(planet, {})

                if chart_pos.get("sign") == context_pos.get("sign"):
                    relevance_score += 0.05
                    similarities.append(f"{planet} in {chart_pos.get('sign')}")
                elif chart_pos.get("house") == context_pos.get("house"):
                    relevance_score += 0.03
                    similarities.append(f"{planet} in {chart_pos.get('house')}th house")

        # Cap relevance score
        relevance_score = min(1.0, relevance_score)

        return {
            "id": chart.id,
            "name": chart.name,
            "category": chart.category,
            "lagna": chart.chart_data.get("lagna"),
            "similarities": similarities,
            "differences": differences,
            "relevant_outcomes": relevant_outcomes,
            "relevance_score": round(relevance_score, 3),
            "legacy": chart.outcomes.get("legacy", "")
        }

    def _process_web_results(self, web_response: WebSearchResponse) -> List[Dict]:
        """Process web search results into research references."""
        references = []

        for result in web_response.results[:5]:
            references.append({
                "title": result.title,
                "url": result.url,
                "content": result.content[:500],
                "source_type": result.source_type,
                "relevance": "web"
            })

        return references

    def _convert_matches_to_profiles(self, matches: List[Dict]) -> List[Dict]:
        """Convert famous chart matches to profile format for aggregation."""
        profiles = []

        for match in matches:
            chart = self.famous_charts_db.get_chart(match["id"])
            if chart:
                profiles.append({
                    "profile_id": chart.id,
                    "name": chart.name,
                    "combined_score": match["relevance_score"],
                    "chart_similarity": match["relevance_score"],
                    "life_similarity": match["relevance_score"],
                    "outcomes": chart.outcomes
                })

        return profiles

    def _synthesize_research(
        self,
        classical_refs: List[Dict],
        famous_matches: List[Dict],
        web_refs: List[Dict],
        pattern_evidence: Optional[PredictionEvidence]
    ) -> Optional[str]:
        """Synthesize research findings into a coherent summary."""
        parts = []

        # Classical foundation
        if classical_refs:
            parts.append("**Classical References:**")
            for ref in classical_refs[:3]:
                parts.append(f"- {ref['source']}: {ref['content'][:200]}...")

        # Famous chart patterns
        if famous_matches:
            parts.append("\n**Historical Patterns:**")
            for match in famous_matches[:3]:
                outcomes = ", ".join(match["relevant_outcomes"][:2])
                parts.append(
                    f"- {match['name']} ({match['category']}): {outcomes}"
                )

        # Pattern evidence summary
        if pattern_evidence and pattern_evidence.primary_outcomes:
            parts.append("\n**Pattern Analysis:**")
            for outcome in pattern_evidence.primary_outcomes[:2]:
                parts.append(
                    f"- {outcome.value}: {outcome.frequency*100:.0f}% frequency"
                )

        # Web insights
        if web_refs:
            parts.append("\n**Contemporary Interpretations:**")
            for ref in web_refs[:2]:
                parts.append(f"- {ref['title']}")

        return "\n".join(parts) if parts else None

    def _calculate_confidence(
        self,
        classical_count: int,
        famous_count: int,
        web_count: int
    ) -> float:
        """Calculate overall research confidence."""
        # Weight factors
        classical_weight = 0.4
        famous_weight = 0.4
        web_weight = 0.2

        # Normalize counts (diminishing returns)
        classical_score = min(1.0, classical_count / 5)
        famous_score = min(1.0, famous_count / 5)
        web_score = min(1.0, web_count / 5)

        confidence = (
            classical_score * classical_weight +
            famous_score * famous_weight +
            web_score * web_weight
        )

        return round(confidence, 3)

    def compare_with_famous(
        self,
        chart_context: Dict,
        category: Optional[str] = None
    ) -> List[ChartComparison]:
        """
        Compare a chart with famous charts.

        Args:
            chart_context: Query chart data
            category: Optional category filter

        Returns:
            List of ChartComparison objects
        """
        comparisons = []

        # Get charts to compare
        if category:
            famous_charts = self.famous_charts_db.get_by_category(category)
        else:
            famous_charts = self.famous_charts_db.get_all_charts()

        for chart in famous_charts:
            comparison = self._compare_charts(chart_context, chart)
            if comparison.relevance_score > 0.2:
                comparisons.append(comparison)

        # Sort by relevance
        comparisons.sort(key=lambda x: x.relevance_score, reverse=True)

        return comparisons[:10]

    def _compare_charts(
        self,
        query_chart: Dict,
        famous_chart: FamousChart
    ) -> ChartComparison:
        """Compare two charts in detail."""
        similarities = []
        differences = []
        relevant_outcomes = []
        score = 0.0

        famous_data = famous_chart.chart_data

        # Compare Lagna
        if query_chart.get("lagna") == famous_data.get("lagna"):
            similarities.append(f"Same Lagna: {query_chart.get('lagna')}")
            score += 0.2

        # Compare planet positions
        query_planets = query_chart.get("planets", {})
        famous_planets = famous_data.get("planets", {})

        for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
            q_pos = query_planets.get(planet, {})
            f_pos = famous_planets.get(planet, {})

            if q_pos.get("sign") == f_pos.get("sign"):
                similarities.append(f"{planet} in same sign ({q_pos.get('sign')})")
                score += 0.1
            else:
                if q_pos.get("sign") and f_pos.get("sign"):
                    differences.append(
                        f"{planet}: {q_pos.get('sign')} vs {f_pos.get('sign')}"
                    )

        # Compare yogas
        query_yogas = {y.get("name") for y in query_chart.get("yogas", [])}
        famous_yogas = {y.get("name") for y in famous_data.get("yogas", [])}

        common = query_yogas & famous_yogas
        for yoga in common:
            similarities.append(f"Both have {yoga} Yoga")
            score += 0.15

        # Extract relevant outcomes
        for key, value in famous_chart.outcomes.items():
            if isinstance(value, dict):
                for k, v in value.items():
                    relevant_outcomes.append(f"{key}.{k}: {v}")
            else:
                relevant_outcomes.append(f"{key}: {value}")

        return ChartComparison(
            famous_chart_id=famous_chart.id,
            famous_chart_name=famous_chart.name,
            similarities=similarities,
            differences=differences[:5],  # Limit differences
            relevant_outcomes=relevant_outcomes[:5],
            relevance_score=min(1.0, score)
        )

    def get_famous_chart_insights(
        self,
        chart_id: str,
        topic: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Get detailed insights about a famous chart.

        Args:
            chart_id: Famous chart ID
            topic: Optional topic focus

        Returns:
            Dict with chart insights
        """
        chart = self.famous_charts_db.get_chart(chart_id)
        if not chart:
            return None

        insights = {
            "name": chart.name,
            "birth_info": {
                "date": chart.birth_date,
                "time": chart.birth_time,
                "place": chart.birth_place
            },
            "category": chart.category,
            "lagna": chart.chart_data.get("lagna"),
            "nakshatra": chart.chart_data.get("nakshatra"),
            "key_yogas": chart.chart_data.get("yogas", []),
            "life_events": chart.life_events,
            "outcomes": chart.outcomes,
            "legacy": chart.outcomes.get("legacy", ""),
            "source": chart.source
        }

        # Add topic-specific insights
        if topic and topic in chart.outcomes:
            insights["topic_focus"] = {
                "topic": topic,
                "outcome": chart.outcomes[topic],
                "related_events": [
                    e for e in chart.life_events
                    if topic.lower() in e.get("category", "").lower()
                ]
            }

        return insights


def create_research_integration(
    knowledge_base_path: Optional[str] = None,
    tavily_api_key: Optional[str] = None
) -> ResearchIntegration:
    """
    Create a research integration instance.

    Args:
        knowledge_base_path: Path to knowledge base
        tavily_api_key: Tavily API key

    Returns:
        ResearchIntegration instance
    """
    return ResearchIntegration(knowledge_base_path, tavily_api_key)


def research_with_famous_charts(
    topic: str,
    chart_context: Optional[Dict] = None
) -> ResearchContext:
    """
    Convenience function to research a topic with famous charts.

    Args:
        topic: Research topic
        chart_context: Optional chart data

    Returns:
        ResearchContext
    """
    integration = ResearchIntegration()
    return integration.research_topic(topic, chart_context)
