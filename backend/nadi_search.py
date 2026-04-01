"""
Nadi Dual-Vector Similarity Search

Implements the pattern matching engine that finds similar charts and life profiles.
Uses dual-vector search with enforced thresholds:
- Chart similarity >= 0.82
- Life similarity >= 0.75

Supports:
- pgvector (PostgreSQL) for production
- NumPy fallback for development/testing
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timezone
import numpy as np

try:
    from .chart_embeddings import ChartEmbeddingModel, generate_chart_embedding
    from .life_embeddings import LifeEmbeddingModel, generate_life_embedding
except ImportError:
    from chart_embeddings import ChartEmbeddingModel, generate_chart_embedding
    from life_embeddings import LifeEmbeddingModel, generate_life_embedding


# Thresholds for similarity matching
CHART_SIMILARITY_THRESHOLD = 0.82
LIFE_SIMILARITY_THRESHOLD = 0.75
DEFAULT_TOP_K = 10


@dataclass
class SimilarProfile:
    """A profile that matches the similarity criteria."""
    profile_id: str
    name: str
    chart_similarity: float
    life_similarity: float
    combined_score: float
    birth_data: Dict
    life_summary: Dict
    key_events: List[Dict]
    outcomes: Dict
    metadata: Dict = field(default_factory=dict)


@dataclass
class SearchResult:
    """Result of a dual-vector search."""
    query_chart_hash: str
    similar_profiles: List[SimilarProfile]
    total_candidates: int
    search_time_ms: float
    thresholds_used: Dict


class NadiSearchEngine:
    """
    Dual-vector similarity search engine.

    Searches for profiles that match both chart and life patterns.
    """

    def __init__(
        self,
        chart_threshold: float = CHART_SIMILARITY_THRESHOLD,
        life_threshold: float = LIFE_SIMILARITY_THRESHOLD
    ):
        """
        Initialize search engine.

        Args:
            chart_threshold: Minimum chart similarity (default 0.82)
            life_threshold: Minimum life similarity (default 0.75)
        """
        self.chart_threshold = chart_threshold
        self.life_threshold = life_threshold
        self.chart_model = ChartEmbeddingModel()
        self.life_model = LifeEmbeddingModel()

        # In-memory storage for development
        self._profiles: Dict[str, Dict] = {}
        self._chart_embeddings: Dict[str, np.ndarray] = {}
        self._life_embeddings: Dict[str, np.ndarray] = {}

    def add_profile(
        self,
        profile_id: str,
        name: str,
        chart_digest: Dict,
        life_profile: Dict,
        outcomes: Dict,
        metadata: Optional[Dict] = None
    ) -> bool:
        """
        Add a profile to the search index.

        Args:
            profile_id: Unique identifier
            name: Profile name (for display)
            chart_digest: Complete chart data
            life_profile: Life events and data
            outcomes: Known outcomes for this profile
            metadata: Additional metadata

        Returns:
            Success status
        """
        # Generate embeddings
        chart_embedding = self.chart_model.generate_embedding(chart_digest)
        life_embedding = self.life_model.generate_embedding(life_profile)

        # Store profile
        self._profiles[profile_id] = {
            "id": profile_id,
            "name": name,
            "chart_digest": chart_digest,
            "life_profile": life_profile,
            "outcomes": outcomes,
            "metadata": metadata or {},
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        self._chart_embeddings[profile_id] = chart_embedding
        self._life_embeddings[profile_id] = life_embedding

        return True

    def search(
        self,
        chart_digest: Dict,
        life_profile: Optional[Dict] = None,
        top_k: int = DEFAULT_TOP_K,
        require_both: bool = True
    ) -> SearchResult:
        """
        Search for similar profiles.

        Args:
            chart_digest: Query chart
            life_profile: Query life profile (optional)
            top_k: Maximum results to return
            require_both: Require both thresholds to be met

        Returns:
            SearchResult with matching profiles
        """
        import time
        start_time = time.time()

        # Generate query embeddings
        query_chart = self.chart_model.generate_embedding(chart_digest)
        query_life = None
        if life_profile:
            query_life = self.life_model.generate_embedding(life_profile)

        # Search
        candidates = []
        for profile_id in self._profiles:
            chart_sim = self._compute_similarity(
                query_chart,
                self._chart_embeddings[profile_id]
            )

            life_sim = 0.0
            if query_life is not None and profile_id in self._life_embeddings:
                life_sim = self._compute_similarity(
                    query_life,
                    self._life_embeddings[profile_id]
                )

            # Check thresholds
            chart_ok = chart_sim >= self.chart_threshold
            life_ok = life_sim >= self.life_threshold if query_life is not None else True

            if require_both:
                if chart_ok and life_ok:
                    candidates.append((profile_id, chart_sim, life_sim))
            else:
                if chart_ok or life_ok:
                    candidates.append((profile_id, chart_sim, life_sim))

        # Sort by combined score
        candidates.sort(
            key=lambda x: (x[1] * 0.6 + x[2] * 0.4) if x[2] > 0 else x[1],
            reverse=True
        )

        # Build results
        similar_profiles = []
        for profile_id, chart_sim, life_sim in candidates[:top_k]:
            profile = self._profiles[profile_id]
            combined = (chart_sim * 0.6 + life_sim * 0.4) if life_sim > 0 else chart_sim

            similar_profiles.append(SimilarProfile(
                profile_id=profile_id,
                name=profile["name"],
                chart_similarity=round(chart_sim, 4),
                life_similarity=round(life_sim, 4),
                combined_score=round(combined, 4),
                birth_data=self._extract_birth_data(profile["chart_digest"]),
                life_summary=self._extract_life_summary(profile["life_profile"]),
                key_events=self._extract_key_events(profile["life_profile"]),
                outcomes=profile["outcomes"],
                metadata=profile["metadata"]
            ))

        search_time = (time.time() - start_time) * 1000

        return SearchResult(
            query_chart_hash=self.chart_model.generate_chart_hash(chart_digest),
            similar_profiles=similar_profiles,
            total_candidates=len(candidates),
            search_time_ms=round(search_time, 2),
            thresholds_used={
                "chart": self.chart_threshold,
                "life": self.life_threshold
            }
        )

    def search_chart_only(
        self,
        chart_digest: Dict,
        top_k: int = DEFAULT_TOP_K
    ) -> SearchResult:
        """
        Search by chart similarity only.

        Args:
            chart_digest: Query chart
            top_k: Maximum results

        Returns:
            SearchResult with matching profiles
        """
        return self.search(
            chart_digest=chart_digest,
            life_profile=None,
            top_k=top_k,
            require_both=False
        )

    def find_similar_charts(
        self,
        chart_digest: Dict,
        min_similarity: float = 0.75,
        top_k: int = 20
    ) -> List[Tuple[str, float]]:
        """
        Find charts similar to the query (relaxed threshold).

        Useful for research and exploration.

        Args:
            chart_digest: Query chart
            min_similarity: Minimum similarity threshold
            top_k: Maximum results

        Returns:
            List of (profile_id, similarity) tuples
        """
        query_embedding = self.chart_model.generate_embedding(chart_digest)

        results = []
        for profile_id, embedding in self._chart_embeddings.items():
            sim = self._compute_similarity(query_embedding, embedding)
            if sim >= min_similarity:
                results.append((profile_id, round(sim, 4)))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def _compute_similarity(
        self,
        embedding1: np.ndarray,
        embedding2: np.ndarray
    ) -> float:
        """Compute cosine similarity."""
        dot = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot / (norm1 * norm2))

    def _extract_birth_data(self, chart_digest: Dict) -> Dict:
        """Extract key birth data for display."""
        return {
            "lagna": chart_digest.get("lagna", ""),
            "moon_sign": chart_digest.get("planets", {}).get("Moon", {}).get("sign", ""),
            "sun_sign": chart_digest.get("planets", {}).get("Sun", {}).get("sign", ""),
            "nakshatra": chart_digest.get("nakshatra", "")
        }

    def _extract_life_summary(self, life_profile: Dict) -> Dict:
        """Extract life summary for display."""
        career = life_profile.get("career", {})
        relationships = life_profile.get("relationships", {})

        return {
            "industry": career.get("industry", ""),
            "career_level": career.get("level", ""),
            "relationship_status": relationships.get("status", ""),
            "has_children": relationships.get("has_children", False)
        }

    def _extract_key_events(self, life_profile: Dict) -> List[Dict]:
        """Extract key life events."""
        events = life_profile.get("life_events", [])

        # Filter to major events
        major_events = [
            e for e in events
            if e.get("impact") == "major"
        ]

        return major_events[:5]  # Top 5

    def get_profile(self, profile_id: str) -> Optional[Dict]:
        """Get a profile by ID."""
        return self._profiles.get(profile_id)

    def get_profile_count(self) -> int:
        """Get total number of indexed profiles."""
        return len(self._profiles)

    def clear_index(self):
        """Clear all indexed profiles."""
        self._profiles.clear()
        self._chart_embeddings.clear()
        self._life_embeddings.clear()


class PgVectorSearchEngine(NadiSearchEngine):
    """
    pgvector-backed search engine for production use.

    Requires PostgreSQL with pgvector extension.
    """

    def __init__(
        self,
        connection_string: str,
        chart_threshold: float = CHART_SIMILARITY_THRESHOLD,
        life_threshold: float = LIFE_SIMILARITY_THRESHOLD
    ):
        """
        Initialize with database connection.

        Args:
            connection_string: PostgreSQL connection string
            chart_threshold: Minimum chart similarity
            life_threshold: Minimum life similarity
        """
        super().__init__(chart_threshold, life_threshold)
        self.connection_string = connection_string
        self._db = None

    async def connect(self):
        """Establish database connection."""
        # Would use asyncpg or similar
        pass

    async def add_profile_async(
        self,
        profile_id: str,
        name: str,
        chart_digest: Dict,
        life_profile: Dict,
        outcomes: Dict,
        metadata: Optional[Dict] = None
    ) -> bool:
        """Add profile to pgvector index."""
        chart_embedding = self.chart_model.generate_embedding(chart_digest)
        life_embedding = self.life_model.generate_embedding(life_profile)

        # SQL would be:
        # INSERT INTO chart_embeddings (profile_id, embedding, ...)
        # VALUES ($1, $2::vector(512), ...)

        # For now, use in-memory fallback
        return super().add_profile(
            profile_id, name, chart_digest, life_profile, outcomes, metadata
        )

    async def search_async(
        self,
        chart_digest: Dict,
        life_profile: Optional[Dict] = None,
        top_k: int = DEFAULT_TOP_K
    ) -> SearchResult:
        """
        Search using pgvector similarity functions.

        Uses:
        - cosine_similarity for chart vectors
        - cosine_similarity for life vectors
        - Combined scoring with thresholds
        """
        # SQL would be:
        # SELECT id, 1 - (chart_embedding <=> $1::vector(512)) as chart_sim,
        #        1 - (life_embedding <=> $2::vector(256)) as life_sim
        # FROM profiles
        # WHERE (1 - (chart_embedding <=> $1)) >= 0.82
        #   AND (1 - (life_embedding <=> $2)) >= 0.75
        # ORDER BY chart_sim * 0.6 + life_sim * 0.4 DESC
        # LIMIT $3

        # For now, use in-memory fallback
        return super().search(chart_digest, life_profile, top_k)


# Convenience functions

def create_search_engine(use_pgvector: bool = False, **kwargs) -> NadiSearchEngine:
    """
    Create appropriate search engine.

    Args:
        use_pgvector: Whether to use pgvector backend
        **kwargs: Additional arguments for engine

    Returns:
        NadiSearchEngine instance
    """
    if use_pgvector:
        return PgVectorSearchEngine(**kwargs)
    return NadiSearchEngine(**kwargs)


def search_similar_profiles(
    chart_digest: Dict,
    life_profile: Optional[Dict] = None,
    engine: Optional[NadiSearchEngine] = None
) -> SearchResult:
    """
    Search for similar profiles.

    Args:
        chart_digest: Query chart
        life_profile: Query life profile
        engine: Search engine (creates new if None)

    Returns:
        SearchResult
    """
    if engine is None:
        engine = NadiSearchEngine()

    return engine.search(chart_digest, life_profile)


def compute_dual_similarity(
    chart1: Dict,
    chart2: Dict,
    life1: Optional[Dict] = None,
    life2: Optional[Dict] = None
) -> Dict:
    """
    Compute dual similarity between two profiles.

    Args:
        chart1, chart2: Chart digests
        life1, life2: Life profiles (optional)

    Returns:
        Dict with chart_similarity, life_similarity, combined_score
    """
    chart_model = ChartEmbeddingModel()
    life_model = LifeEmbeddingModel()

    # Chart similarity
    emb1 = chart_model.generate_embedding(chart1)
    emb2 = chart_model.generate_embedding(chart2)
    chart_sim = float(np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2)))

    # Life similarity
    life_sim = 0.0
    if life1 and life2:
        lemb1 = life_model.generate_embedding(life1)
        lemb2 = life_model.generate_embedding(life2)
        life_sim = float(np.dot(lemb1, lemb2) / (np.linalg.norm(lemb1) * np.linalg.norm(lemb2)))

    # Combined
    combined = (chart_sim * 0.6 + life_sim * 0.4) if life_sim > 0 else chart_sim

    return {
        "chart_similarity": round(chart_sim, 4),
        "life_similarity": round(life_sim, 4),
        "combined_score": round(combined, 4),
        "meets_chart_threshold": chart_sim >= CHART_SIMILARITY_THRESHOLD,
        "meets_life_threshold": life_sim >= LIFE_SIMILARITY_THRESHOLD,
        "meets_both_thresholds": (
            chart_sim >= CHART_SIMILARITY_THRESHOLD and
            life_sim >= LIFE_SIMILARITY_THRESHOLD
        )
    }
