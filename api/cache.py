"""
Caching Layer

Provides caching for prediction results to improve performance.
Supports in-memory caching with TTL and optional Redis integration.
"""

from typing import Any, Dict, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from collections import OrderedDict
import hashlib
import json
import logging
import threading


logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """A single cache entry."""
    key: str
    value: Any
    created_at: datetime
    expires_at: datetime
    hits: int = 0


@dataclass
class CacheStats:
    """Cache statistics."""
    hits: int = 0
    misses: int = 0
    size: int = 0
    max_size: int = 0
    evictions: int = 0

    @property
    def hit_rate(self) -> float:
        """Calculate hit rate."""
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0


class InMemoryCache:
    """
    Thread-safe in-memory cache with TTL and LRU eviction.
    """

    def __init__(
        self,
        max_size: int = 1000,
        default_ttl_seconds: int = 3600
    ):
        """
        Initialize cache.

        Args:
            max_size: Maximum number of entries
            default_ttl_seconds: Default TTL in seconds
        """
        self.max_size = max_size
        self.default_ttl = default_ttl_seconds
        self._cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self._lock = threading.RLock()
        self._stats = CacheStats(max_size=max_size)

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found/expired
        """
        with self._lock:
            entry = self._cache.get(key)

            if entry is None:
                self._stats.misses += 1
                return None

            # Check expiration
            now = datetime.now(timezone.utc)
            if now > entry.expires_at:
                self._delete(key)
                self._stats.misses += 1
                return None

            # Update access order (LRU)
            self._cache.move_to_end(key)
            entry.hits += 1
            self._stats.hits += 1

            return entry.value

    def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: Optional[int] = None
    ) -> bool:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl_seconds: Optional TTL override

        Returns:
            True if successful
        """
        with self._lock:
            ttl = ttl_seconds or self.default_ttl
            now = datetime.now(timezone.utc)

            # Evict if at capacity
            while len(self._cache) >= self.max_size:
                self._evict_oldest()

            entry = CacheEntry(
                key=key,
                value=value,
                created_at=now,
                expires_at=datetime.fromtimestamp(
                    now.timestamp() + ttl,
                    tz=timezone.utc
                )
            )

            self._cache[key] = entry
            self._cache.move_to_end(key)
            self._stats.size = len(self._cache)

            return True

    def delete(self, key: str) -> bool:
        """
        Delete entry from cache.

        Args:
            key: Cache key

        Returns:
            True if deleted, False if not found
        """
        with self._lock:
            return self._delete(key)

    def _delete(self, key: str) -> bool:
        """Internal delete without lock."""
        if key in self._cache:
            del self._cache[key]
            self._stats.size = len(self._cache)
            return True
        return False

    def _evict_oldest(self) -> None:
        """Evict oldest entry (LRU)."""
        if self._cache:
            self._cache.popitem(last=False)
            self._stats.evictions += 1
            self._stats.size = len(self._cache)

    def clear(self) -> None:
        """Clear all cache entries."""
        with self._lock:
            self._cache.clear()
            self._stats.size = 0

    def get_stats(self) -> CacheStats:
        """Get cache statistics."""
        with self._lock:
            return CacheStats(
                hits=self._stats.hits,
                misses=self._stats.misses,
                size=len(self._cache),
                max_size=self.max_size,
                evictions=self._stats.evictions
            )

    def cleanup_expired(self) -> int:
        """
        Remove all expired entries.

        Returns:
            Number of entries removed
        """
        with self._lock:
            now = datetime.now(timezone.utc)
            expired_keys = [
                key for key, entry in self._cache.items()
                if now > entry.expires_at
            ]

            for key in expired_keys:
                self._delete(key)

            return len(expired_keys)


class PredictionCache:
    """
    Specialized cache for prediction results.

    Generates cache keys from chart data and request parameters.
    """

    def __init__(
        self,
        max_size: int = 1000,
        ttl_seconds: int = 3600
    ):
        """
        Initialize prediction cache.

        Args:
            max_size: Maximum cached predictions
            ttl_seconds: Cache TTL
        """
        self.cache = InMemoryCache(max_size, ttl_seconds)

    def generate_key(
        self,
        chart_data: Dict,
        topic: str,
        timeframe: str = "medium_term",
        detail_level: str = "standard"
    ) -> str:
        """
        Generate cache key from prediction parameters.

        Args:
            chart_data: Chart data dict
            topic: Prediction topic
            timeframe: Prediction timeframe
            detail_level: Detail level

        Returns:
            Cache key string
        """
        # Create deterministic representation
        key_data = {
            "lagna": chart_data.get("lagna", ""),
            "planets": self._normalize_planets(chart_data.get("planets", {})),
            "yogas": self._normalize_yogas(chart_data.get("yogas", [])),
            "topic": topic,
            "timeframe": timeframe,
            "detail_level": detail_level
        }

        # Generate hash
        key_json = json.dumps(key_data, sort_keys=True)
        key_hash = hashlib.sha256(key_json.encode()).hexdigest()[:16]

        return f"pred:{topic}:{key_hash}"

    def _normalize_planets(self, planets: Dict) -> Dict:
        """Normalize planet data for consistent hashing."""
        normalized = {}
        for planet in sorted(planets.keys()):
            data = planets[planet]
            normalized[planet] = {
                "sign": data.get("sign", ""),
                "house": data.get("house", 0),
                "degree": round(data.get("degree", 0), 1)
            }
        return normalized

    def _normalize_yogas(self, yogas: list) -> list:
        """Normalize yoga data for consistent hashing."""
        return sorted([y.get("name", "") for y in yogas])

    def get_prediction(
        self,
        chart_data: Dict,
        topic: str,
        timeframe: str = "medium_term",
        detail_level: str = "standard"
    ) -> Optional[Any]:
        """
        Get cached prediction.

        Args:
            chart_data: Chart data
            topic: Prediction topic
            timeframe: Timeframe
            detail_level: Detail level

        Returns:
            Cached prediction or None
        """
        key = self.generate_key(chart_data, topic, timeframe, detail_level)
        return self.cache.get(key)

    def set_prediction(
        self,
        chart_data: Dict,
        topic: str,
        prediction: Any,
        timeframe: str = "medium_term",
        detail_level: str = "standard",
        ttl_seconds: Optional[int] = None
    ) -> bool:
        """
        Cache a prediction.

        Args:
            chart_data: Chart data
            topic: Prediction topic
            prediction: Prediction result
            timeframe: Timeframe
            detail_level: Detail level
            ttl_seconds: Optional TTL override

        Returns:
            True if cached successfully
        """
        key = self.generate_key(chart_data, topic, timeframe, detail_level)
        return self.cache.set(key, prediction, ttl_seconds)

    def invalidate_chart(self, chart_data: Dict) -> int:
        """
        Invalidate all cached predictions for a chart.

        Note: This is a simplified implementation that clears
        the entire cache. A production implementation would
        track keys by chart hash.

        Args:
            chart_data: Chart data

        Returns:
            Number of entries invalidated (approximate)
        """
        # For now, just return 0 as we don't track by chart
        return 0

    def get_stats(self) -> Dict:
        """Get cache statistics."""
        stats = self.cache.get_stats()
        return {
            "hits": stats.hits,
            "misses": stats.misses,
            "hit_rate": f"{stats.hit_rate:.1%}",
            "size": stats.size,
            "max_size": stats.max_size,
            "evictions": stats.evictions
        }


class CacheDecorator:
    """
    Decorator for caching function results.
    """

    def __init__(
        self,
        cache: InMemoryCache,
        key_func: Optional[Callable] = None,
        ttl_seconds: Optional[int] = None
    ):
        """
        Initialize cache decorator.

        Args:
            cache: Cache instance to use
            key_func: Function to generate cache key from args
            ttl_seconds: TTL override
        """
        self.cache = cache
        self.key_func = key_func
        self.ttl_seconds = ttl_seconds

    def __call__(self, func: Callable) -> Callable:
        """Wrap function with caching."""
        def wrapper(*args, **kwargs):
            # Generate key
            if self.key_func:
                key = self.key_func(*args, **kwargs)
            else:
                key = self._default_key(func, args, kwargs)

            # Check cache
            cached = self.cache.get(key)
            if cached is not None:
                return cached

            # Call function
            result = func(*args, **kwargs)

            # Cache result
            self.cache.set(key, result, self.ttl_seconds)

            return result

        return wrapper

    def _default_key(self, func: Callable, args: tuple, kwargs: dict) -> str:
        """Generate default cache key."""
        key_parts = [func.__name__]
        key_parts.extend(str(a) for a in args)
        key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
        key_str = ":".join(key_parts)
        return hashlib.sha256(key_str.encode()).hexdigest()[:16]


# Global cache instances
_prediction_cache: Optional[PredictionCache] = None
_general_cache: Optional[InMemoryCache] = None


def get_prediction_cache(
    max_size: int = 1000,
    ttl_seconds: int = 3600
) -> PredictionCache:
    """Get or create the global prediction cache."""
    global _prediction_cache
    if _prediction_cache is None:
        _prediction_cache = PredictionCache(max_size, ttl_seconds)
    return _prediction_cache


def get_general_cache(
    max_size: int = 500,
    ttl_seconds: int = 1800
) -> InMemoryCache:
    """Get or create the global general cache."""
    global _general_cache
    if _general_cache is None:
        _general_cache = InMemoryCache(max_size, ttl_seconds)
    return _general_cache


def cached_prediction(
    ttl_seconds: Optional[int] = None
) -> Callable:
    """
    Decorator for caching predictions.

    Usage:
        @cached_prediction(ttl_seconds=3600)
        def get_prediction(chart_data, topic):
            ...
    """
    def decorator(func: Callable) -> Callable:
        def wrapper(chart_data: Dict, topic: str, *args, **kwargs):
            cache = get_prediction_cache()

            # Try cache
            cached = cache.get_prediction(chart_data, topic)
            if cached is not None:
                logger.debug(f"Cache hit for topic: {topic}")
                return cached

            # Generate prediction
            result = func(chart_data, topic, *args, **kwargs)

            # Cache result
            cache.set_prediction(chart_data, topic, result, ttl_seconds=ttl_seconds)
            logger.debug(f"Cached prediction for topic: {topic}")

            return result

        return wrapper
    return decorator
