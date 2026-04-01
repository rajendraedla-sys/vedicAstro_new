"""
Tavily Web Search Integration for Jyotish Research

Provides web search capabilities for:
- Contemporary astrological interpretations
- Research papers on Vedic astrology
- Cross-referencing classical concepts
- Current planetary transit analysis

Supports Tavily API when available, with fallback to basic search.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
import os

# Try to import Tavily
try:
    from tavily import TavilyClient
    TAVILY_AVAILABLE = True
except ImportError:
    TAVILY_AVAILABLE = False
    TavilyClient = None


@dataclass
class SearchResult:
    """A single search result."""
    title: str
    url: str
    content: str
    score: float
    source_type: str  # "academic", "traditional", "modern", "general"
    published_date: Optional[str] = None


@dataclass
class WebSearchResponse:
    """Response from web search."""
    query: str
    results: List[SearchResult]
    total_results: int
    search_time: float
    sources_used: List[str]


# Priority domains for astrological content
PRIORITY_DOMAINS = {
    "academic": [
        "jstor.org",
        "academia.edu",
        "researchgate.net",
        "arxiv.org",
        "springer.com"
    ],
    "traditional": [
        "astrosage.com",
        "vedanet.com",
        "astrojyoti.com",
        "jyotishvidya.com",
        "saptarishisastrology.com",
        "vedicheritage.gov.in"
    ],
    "modern": [
        "cafeastrology.com",
        "astro.com",
        "astrologyzone.com",
        "astrostyle.com"
    ]
}

# Blocked domains (low quality or irrelevant)
BLOCKED_DOMAINS = [
    "pinterest.com",
    "facebook.com",
    "twitter.com",
    "instagram.com",
    "tiktok.com",
    "youtube.com"  # Videos not useful for text search
]


class TavilySearchClient:
    """
    Web search client using Tavily API.

    Provides astrologically-focused web search with:
    - Query optimization for Jyotish terms
    - Source prioritization
    - Result filtering and scoring
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Tavily client.

        Args:
            api_key: Tavily API key. If not provided, reads from TAVILY_API_KEY env var.
        """
        self.api_key = api_key or os.environ.get("TAVILY_API_KEY")
        self.client = None

        if TAVILY_AVAILABLE and self.api_key:
            self.client = TavilyClient(api_key=self.api_key)

    def is_available(self) -> bool:
        """Check if Tavily search is available."""
        return self.client is not None

    def search(
        self,
        query: str,
        topic: Optional[str] = None,
        max_results: int = 10,
        include_academic: bool = True,
        search_depth: str = "advanced"
    ) -> WebSearchResponse:
        """
        Search the web for astrological information.

        Args:
            query: Search query
            topic: Optional topic for query optimization
            max_results: Maximum number of results
            include_academic: Whether to prioritize academic sources
            search_depth: "basic" or "advanced"

        Returns:
            WebSearchResponse with ranked results
        """
        start_time = datetime.now(timezone.utc)

        # Optimize query for Jyotish
        optimized_query = self._optimize_query(query, topic)

        if self.client:
            return self._search_tavily(
                optimized_query, max_results, include_academic, search_depth, start_time
            )
        else:
            return self._search_fallback(optimized_query, max_results, start_time)

    def _optimize_query(self, query: str, topic: Optional[str] = None) -> str:
        """Optimize query for astrological search."""
        # Add Jyotish context if not present
        jyotish_terms = ["jyotish", "vedic astrology", "hindu astrology"]
        query_lower = query.lower()

        has_context = any(term in query_lower for term in jyotish_terms)

        if not has_context:
            # Add context based on topic
            if topic:
                topic_context = {
                    "career": "vedic astrology career profession 10th house",
                    "marriage": "jyotish marriage spouse 7th house venus",
                    "wealth": "vedic astrology wealth dhana yoga 2nd house",
                    "health": "jyotish health 6th house saturn mars",
                    "children": "vedic astrology children 5th house jupiter",
                    "education": "jyotish education 4th house mercury",
                    "spiritual": "vedic astrology spiritual moksha 12th house ketu",
                    "dasha": "vimshottari dasha vedic astrology planetary periods",
                    "transit": "gochara vedic astrology planetary transit",
                    "yoga": "jyotish yoga planetary combinations"
                }
                context = topic_context.get(topic, "vedic astrology jyotish")
                return f"{query} {context}"
            else:
                return f"{query} vedic astrology jyotish"

        return query

    def _search_tavily(
        self,
        query: str,
        max_results: int,
        include_academic: bool,
        search_depth: str,
        start_time: datetime
    ) -> WebSearchResponse:
        """Perform search using Tavily API."""
        try:
            # Build include domains
            include_domains = []
            if include_academic:
                include_domains.extend(PRIORITY_DOMAINS["academic"])
            include_domains.extend(PRIORITY_DOMAINS["traditional"])

            response = self.client.search(
                query=query,
                search_depth=search_depth,
                max_results=max_results * 2,  # Get more for filtering
                include_domains=include_domains[:10] if include_domains else None,
                exclude_domains=BLOCKED_DOMAINS
            )

            # Parse results
            results = []
            sources_used = set()

            for item in response.get("results", []):
                source_type = self._classify_source(item.get("url", ""))

                result = SearchResult(
                    title=item.get("title", ""),
                    url=item.get("url", ""),
                    content=item.get("content", ""),
                    score=item.get("score", 0.0),
                    source_type=source_type,
                    published_date=item.get("published_date")
                )
                results.append(result)
                sources_used.add(self._extract_domain(item.get("url", "")))

            # Re-rank results
            ranked_results = self._rank_results(results)[:max_results]

            search_time = (datetime.now(timezone.utc) - start_time).total_seconds()

            return WebSearchResponse(
                query=query,
                results=ranked_results,
                total_results=len(ranked_results),
                search_time=search_time,
                sources_used=list(sources_used)
            )

        except Exception as e:
            # Return empty response on error
            return WebSearchResponse(
                query=query,
                results=[],
                total_results=0,
                search_time=0.0,
                sources_used=[]
            )

    def _search_fallback(
        self,
        query: str,
        max_results: int,
        start_time: datetime
    ) -> WebSearchResponse:
        """Fallback when Tavily is not available."""
        # Return empty results - actual search not possible without API
        search_time = (datetime.now(timezone.utc) - start_time).total_seconds()

        return WebSearchResponse(
            query=query,
            results=[],
            total_results=0,
            search_time=search_time,
            sources_used=[]
        )

    def _classify_source(self, url: str) -> str:
        """Classify source type based on URL."""
        url_lower = url.lower()

        for source_type, domains in PRIORITY_DOMAINS.items():
            for domain in domains:
                if domain in url_lower:
                    return source_type

        return "general"

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc.replace("www.", "")
        except Exception:
            return url

    def _rank_results(self, results: List[SearchResult]) -> List[SearchResult]:
        """Re-rank results based on source quality and relevance."""
        # Source type weights
        type_weights = {
            "academic": 1.5,
            "traditional": 1.3,
            "modern": 1.1,
            "general": 1.0
        }

        # Calculate adjusted scores
        scored_results = []
        for result in results:
            weight = type_weights.get(result.source_type, 1.0)
            adjusted_score = result.score * weight
            scored_results.append((result, adjusted_score))

        # Sort by adjusted score
        scored_results.sort(key=lambda x: x[1], reverse=True)

        # Update scores and return
        ranked = []
        for result, adj_score in scored_results:
            result.score = round(adj_score, 4)
            ranked.append(result)

        return ranked

    def search_for_concept(
        self,
        concept: str,
        context: Optional[Dict] = None
    ) -> WebSearchResponse:
        """
        Search for a specific Jyotish concept.

        Args:
            concept: Concept like "Gaja Kesari Yoga", "Vimshottari Dasha"
            context: Optional context (chart data, etc.)

        Returns:
            WebSearchResponse with relevant results
        """
        # Build focused query
        query_parts = [concept, "vedic astrology", "interpretation"]

        if context:
            # Add relevant context
            if "lagna" in context:
                query_parts.append(f"{context['lagna']} ascendant")
            if "planet" in context:
                query_parts.append(context["planet"])

        query = " ".join(query_parts)

        return self.search(query, topic="yoga", max_results=5)

    def search_for_transit(
        self,
        planet: str,
        sign: str,
        house: Optional[int] = None
    ) -> WebSearchResponse:
        """
        Search for transit interpretation.

        Args:
            planet: Transiting planet
            sign: Sign being transited
            house: Optional house number

        Returns:
            WebSearchResponse with transit info
        """
        query_parts = [f"{planet} transit", sign, "vedic astrology", "effects"]

        if house:
            query_parts.append(f"{house}th house")

        query = " ".join(query_parts)

        return self.search(query, topic="transit", max_results=5)

    def search_classical_reference(
        self,
        text: str,
        verse: Optional[str] = None
    ) -> WebSearchResponse:
        """
        Search for classical text references.

        Args:
            text: Classical text name (BPHS, Jataka Parijata, etc.)
            verse: Optional specific verse

        Returns:
            WebSearchResponse with text references
        """
        query_parts = [text, "vedic astrology", "classical"]

        if verse:
            query_parts.append(f"verse {verse}")

        query = " ".join(query_parts)

        return self.search(query, include_academic=True, max_results=5)


class CitationExtractor:
    """Extracts and formats citations from search results."""

    def extract_citations(
        self,
        results: List[SearchResult],
        format: str = "apa"
    ) -> List[Dict]:
        """
        Extract citations from search results.

        Args:
            results: List of SearchResult
            format: Citation format ("apa", "mla", "chicago")

        Returns:
            List of citation dicts
        """
        citations = []

        for i, result in enumerate(results):
            citation = {
                "index": i + 1,
                "title": result.title,
                "url": result.url,
                "source_type": result.source_type,
                "accessed_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                "formatted": self._format_citation(result, format)
            }
            citations.append(citation)

        return citations

    def _format_citation(self, result: SearchResult, format: str) -> str:
        """Format a single citation."""
        domain = self._extract_domain(result.url)
        date = datetime.now(timezone.utc).strftime("%B %d, %Y")

        if format == "apa":
            return f"{result.title}. ({date}). Retrieved from {result.url}"
        elif format == "mla":
            return f'"{result.title}." {domain}, {date}, {result.url}.'
        elif format == "chicago":
            return f'"{result.title}." {domain}. Accessed {date}. {result.url}.'
        else:
            return f"{result.title} - {result.url}"

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc.replace("www.", "")
        except Exception:
            return "Unknown Source"


def create_search_client(api_key: Optional[str] = None) -> TavilySearchClient:
    """
    Create a Tavily search client instance.

    Args:
        api_key: Optional API key

    Returns:
        TavilySearchClient instance
    """
    return TavilySearchClient(api_key)


def search_jyotish_topic(
    topic: str,
    chart_context: Optional[Dict] = None
) -> WebSearchResponse:
    """
    Convenience function to search for a Jyotish topic.

    Args:
        topic: Topic to search
        chart_context: Optional chart data for context

    Returns:
        WebSearchResponse
    """
    client = TavilySearchClient()

    query_parts = [topic]

    if chart_context:
        if "lagna" in chart_context:
            query_parts.append(chart_context["lagna"])
        if "dasha_lord" in chart_context:
            query_parts.append(f"{chart_context['dasha_lord']} dasha")

    query = " ".join(query_parts)

    return client.search(query, topic=topic.lower())


def search_and_cite(
    query: str,
    max_results: int = 5
) -> Tuple[WebSearchResponse, List[Dict]]:
    """
    Search and extract citations.

    Args:
        query: Search query
        max_results: Maximum results

    Returns:
        Tuple of (WebSearchResponse, citations)
    """
    client = TavilySearchClient()
    extractor = CitationExtractor()

    response = client.search(query, max_results=max_results)
    citations = extractor.extract_citations(response.results)

    return response, citations
