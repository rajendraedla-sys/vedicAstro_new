"""
Rule Retriever - Unified Interface to Query 1,389 Validated Astrological Rules
===============================================================================

This module provides a high-performance interface to query the validated rules
from refined_rules_llm.json for:
1. Full horoscope report generation (per-bhava analysis)
2. Oracle Q&A (past/present/future question answering)

Rule Types Available:
- yoga (403): Raja, Dhana, Nabhasa, health, marriage, etc.
- house_lord (149): Complete 12×12 bhava lord grid
- planet_placement (108): All 9 planets × 12 houses
- planet_in_sign (108): All 9 planets × 12 signs
- dasha (87): MD-AD combinations
- nadi (86): Bhrigu, Suka, Secrets Nadi patterns
- timing (65): KN Rao, Narayana Dasa, BTR methods
- medical (61): Disease indicators, Ayurveda mapping
- transit (54): Planet-over-planet transit effects
- jaimini (52): Chara karakas, Arudha, Upapada
- dignity (49): Avasthas, combustion, retrograde
- divisional (43): D2, D3, D9, D10, D60 rules
- event_house_mapping (32): Life events → house combinations
- nakshatra (30): 27 nakshatras + star lord exchanges
- aspect (18): Special aspects + sign aspects
"""

import json
import logging
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from collections import defaultdict

logger = logging.getLogger(__name__)

# Astrological constants
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

# Sign lords for house lord calculations
SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}

# Topic to houses mapping
TOPIC_HOUSES = {
    "career": [10, 6, 2, 11],
    "marriage": [7, 2, 11, 5],
    "wealth": [2, 11, 5, 9],
    "children": [5, 9, 2],
    "health": [1, 6, 8, 12],
    "education": [4, 5, 9],
    "travel": [9, 12, 3, 7],
    "spiritual": [9, 12, 5, 8],
    "property": [4, 2, 11],
    "general": [1, 10, 7, 4],
}

# Topic to planets mapping
TOPIC_PLANETS = {
    "career": ["Sun", "Saturn", "Mercury", "Jupiter", "Mars"],
    "marriage": ["Venus", "Jupiter", "Moon", "Mars"],
    "wealth": ["Jupiter", "Venus", "Mercury", "Moon"],
    "children": ["Jupiter", "Moon", "Venus"],
    "health": ["Sun", "Moon", "Mars", "Saturn"],
    "education": ["Mercury", "Jupiter", "Moon"],
    "travel": ["Moon", "Rahu", "Jupiter", "Saturn"],
    "spiritual": ["Jupiter", "Ketu", "Moon", "Sun"],
}

# Temporal keywords for question classification
PAST_KEYWORDS = ["did", "was", "were", "happened", "occurred", "when did", "have you", "had", "experienced"]
PRESENT_KEYWORDS = ["is", "am", "are", "currently", "now", "happening", "ongoing", "today"]
FUTURE_KEYWORDS = ["will", "shall", "when will", "going to", "prediction", "forecast", "future", "upcoming"]


@dataclass
class MatchedRule:
    """A rule matched to a specific chart."""
    rule_hash: str
    rule_type: str
    domain: str
    condition_text: str
    result_text: str
    refined_text: str
    classical_reference: str
    nature: str  # benefic, malefic, mixed
    llm_confidence: float
    match_score: float  # How well it matches this chart (0-1)
    matched_factors: List[str]  # What chart elements triggered this match

    def to_dict(self) -> Dict:
        return {
            "rule_hash": self.rule_hash,
            "rule_type": self.rule_type,
            "domain": self.domain,
            "condition": self.condition_text,
            "result": self.result_text,
            "refined_text": self.refined_text,
            "classical_reference": self.classical_reference,
            "nature": self.nature,
            "confidence": self.llm_confidence,
            "match_score": self.match_score,
            "matched_factors": self.matched_factors
        }


@dataclass
class BhavaRules:
    """8-layer rules for a specific bhava."""
    house: int
    house_lord: str
    house_lord_position: int

    # Layer 1: House lord placement rules
    lord_placement_rules: List[MatchedRule] = field(default_factory=list)

    # Layer 2: Planets in this house
    planets_in_house_rules: List[MatchedRule] = field(default_factory=list)

    # Layer 3: Aspects on this house
    aspect_rules: List[MatchedRule] = field(default_factory=list)

    # Layer 4: Dignity of house lord (planet in sign)
    dignity_rules: List[MatchedRule] = field(default_factory=list)

    # Layer 5: Avastha rules (degree-based)
    avastha_rules: List[MatchedRule] = field(default_factory=list)

    # Layer 6: Nadi combination rules
    nadi_rules: List[MatchedRule] = field(default_factory=list)

    # Layer 7: Yoga rules involving this house
    yoga_rules: List[MatchedRule] = field(default_factory=list)

    def all_rules(self) -> List[MatchedRule]:
        """Return all rules across all layers."""
        return (
            self.lord_placement_rules +
            self.planets_in_house_rules +
            self.aspect_rules +
            self.dignity_rules +
            self.avastha_rules +
            self.nadi_rules +
            self.yoga_rules
        )

    def top_rules(self, limit: int = 10) -> List[MatchedRule]:
        """Return top rules sorted by match score."""
        all_r = self.all_rules()
        return sorted(all_r, key=lambda r: -r.match_score)[:limit]


class RuleRetriever:
    """
    Unified interface to query 1,389 validated astrological rules.
    Pre-indexes rules for O(1) lookups and provides chart-specific matching.
    """

    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, rules_path: str = None):
        if self._initialized:
            return

        self.rules_path = Path(rules_path) if rules_path else (
            Path(__file__).parent / "extracted_knowledge" / "refined_rules_llm.json"
        )

        # All rules
        self.all_rules: List[Dict] = []

        # Indexes for fast lookup
        self.rules_by_type: Dict[str, List[int]] = defaultdict(list)
        self.rules_by_domain: Dict[str, List[int]] = defaultdict(list)
        self.rules_by_planet: Dict[str, List[int]] = defaultdict(list)
        self.rules_by_house: Dict[int, List[int]] = defaultdict(list)
        self.rules_by_sign: Dict[str, List[int]] = defaultdict(list)

        # Load and index rules
        self._load_rules()
        self._build_indexes()

        RuleRetriever._initialized = True
        logger.info(f"RuleRetriever initialized with {len(self.all_rules)} rules")

    def _load_rules(self):
        """Load rules from JSON file."""
        if not self.rules_path.exists():
            logger.error(f"Rules file not found: {self.rules_path}")
            return

        try:
            with open(self.rules_path, "r", encoding="utf-8") as f:
                self.all_rules = json.load(f)
            logger.info(f"Loaded {len(self.all_rules)} rules from {self.rules_path}")
        except Exception as e:
            logger.error(f"Failed to load rules: {e}")

    def _build_indexes(self):
        """Build inverted indexes for fast lookup."""
        for idx, rule in enumerate(self.all_rules):
            # Index by type
            rule_type = rule.get("rule_type", "general")
            self.rules_by_type[rule_type].append(idx)

            # Index by domain
            domain = rule.get("domain", "general")
            self.rules_by_domain[domain].append(idx)

            # Index by planets
            condition = rule.get("condition", {})
            planets = condition.get("planets", [])
            for planet in planets:
                self.rules_by_planet[planet.lower()].append(idx)

            # Index by houses
            houses = condition.get("houses", [])
            for house in houses:
                if isinstance(house, int) and 1 <= house <= 12:
                    self.rules_by_house[house].append(idx)

            # Extract planets and houses from condition description if not structured
            desc = condition.get("description", "") if isinstance(condition, dict) else str(condition)
            for planet in PLANETS:
                if planet.lower() in desc.lower() and planet.lower() not in [p.lower() for p in planets]:
                    self.rules_by_planet[planet.lower()].append(idx)

            # Extract signs
            for sign in SIGNS:
                if sign.lower() in desc.lower():
                    self.rules_by_sign[sign.lower()].append(idx)

        logger.info(f"Built indexes: {len(self.rules_by_type)} types, "
                   f"{len(self.rules_by_planet)} planets, {len(self.rules_by_house)} houses")

    def _get_chart_features(self, chart_digest: Dict) -> Dict:
        """Extract features from chart for rule matching."""
        features = {
            "lagna": chart_digest.get("lagna", ""),
            "planets": {},
            "houses": {},
            "conjunctions": [],
            "dasha": chart_digest.get("active_dasha", {}),
            "yogas": chart_digest.get("yogas", [])
        }

        planets_data = chart_digest.get("planets", {})

        # Build planet features
        for planet, data in planets_data.items():
            if planet == "Lagna":
                continue
            if isinstance(data, dict):
                features["planets"][planet] = {
                    "sign": data.get("sign", ""),
                    "house": data.get("house", 0),
                    "degree": data.get("degree", 15),
                    "nakshatra": data.get("nakshatra", ""),
                    "retro": data.get("retro", False),
                    "dignity": data.get("dignity", "")
                }

        # Build house features (planets in each house)
        for house in range(1, 13):
            features["houses"][house] = []
            for planet, data in features["planets"].items():
                if data.get("house") == house:
                    features["houses"][house].append(planet)

        # Find conjunctions (planets in same sign)
        sign_planets = defaultdict(list)
        for planet, data in features["planets"].items():
            sign = data.get("sign", "")
            if sign:
                sign_planets[sign].append(planet)

        for sign, planets in sign_planets.items():
            if len(planets) >= 2:
                features["conjunctions"].append({"planets": planets, "sign": sign})

        return features

    def _calculate_match_score(self, rule: Dict, features: Dict) -> Tuple[float, List[str]]:
        """Calculate how well a rule matches the chart features."""
        score = 0.0
        matched_factors = []

        condition = rule.get("condition", {})
        if isinstance(condition, str):
            condition = {"description": condition}

        rule_planets = condition.get("planets", [])
        rule_houses = condition.get("houses", [])
        desc = condition.get("description", "")

        # Match planets
        for planet in rule_planets:
            if planet in features["planets"]:
                score += 0.3
                matched_factors.append(f"{planet} present")

        # Match houses
        for house in rule_houses:
            if isinstance(house, int) and 1 <= house <= 12:
                planets_in_house = features["houses"].get(house, [])
                if planets_in_house:
                    score += 0.2
                    matched_factors.append(f"House {house}: {', '.join(planets_in_house)}")

        # Match planet in sign (dignity)
        for planet in rule_planets:
            if planet in features["planets"]:
                planet_sign = features["planets"][planet].get("sign", "")
                if planet_sign.lower() in desc.lower():
                    score += 0.2
                    matched_factors.append(f"{planet} in {planet_sign}")

        # Match dasha
        dasha = features.get("dasha", {})
        maha = dasha.get("maha_dasha", "")
        antar = dasha.get("antar_dasha", "")
        if maha and maha.lower() in desc.lower():
            score += 0.15
            matched_factors.append(f"{maha} Mahadasha active")
        if antar and antar.lower() in desc.lower():
            score += 0.1
            matched_factors.append(f"{antar} Antardasha active")

        # Boost for yoga matches
        chart_yogas = [y.get("name", "").lower() for y in features.get("yogas", [])]
        rule_hash = rule.get("rule_hash", "").lower()
        for yoga in chart_yogas:
            if yoga in rule_hash or yoga in desc.lower():
                score += 0.25
                matched_factors.append(f"Yoga match: {yoga}")

        # Normalize score
        score = min(score, 1.0)

        return score, matched_factors

    def _rule_to_matched(self, rule: Dict, match_score: float, matched_factors: List[str]) -> MatchedRule:
        """Convert raw rule dict to MatchedRule object."""
        condition = rule.get("condition", {})
        result = rule.get("result", {})

        condition_text = condition.get("description", str(condition)) if isinstance(condition, dict) else str(condition)
        result_text = result.get("description", str(result)) if isinstance(result, dict) else str(result)
        nature = result.get("nature", "mixed") if isinstance(result, dict) else "mixed"

        return MatchedRule(
            rule_hash=rule.get("rule_hash", ""),
            rule_type=rule.get("rule_type", "general"),
            domain=rule.get("domain", "general"),
            condition_text=condition_text,
            result_text=result_text,
            refined_text=rule.get("refined_text", result_text[:200]),
            classical_reference=rule.get("classical_reference", ""),
            nature=nature,
            llm_confidence=rule.get("llm_confidence", 0.8),
            match_score=match_score,
            matched_factors=matched_factors
        )

    def get_rules_for_chart(
        self,
        chart_digest: Dict,
        topic: str = None,
        rule_types: List[str] = None,
        min_score: float = 0.2,
        limit: int = 20
    ) -> List[MatchedRule]:
        """
        Get rules matched to this specific chart, sorted by relevance.

        Args:
            chart_digest: Chart data with planets, houses, dasha, yogas
            topic: Optional topic filter (career, marriage, wealth, etc.)
            rule_types: Optional list of rule types to include
            min_score: Minimum match score threshold
            limit: Maximum rules to return

        Returns:
            List of MatchedRule objects sorted by match_score
        """
        features = self._get_chart_features(chart_digest)

        # Get candidate rule indices
        candidate_indices = set()

        # Add rules for planets in chart
        for planet in features["planets"]:
            candidate_indices.update(self.rules_by_planet.get(planet.lower(), []))

        # Add rules for occupied houses
        for house, planets in features["houses"].items():
            if planets:
                candidate_indices.update(self.rules_by_house.get(house, []))

        # Filter by topic/domain
        if topic:
            domain_indices = set(self.rules_by_domain.get(topic.lower(), []))
            # Also include general domain
            domain_indices.update(self.rules_by_domain.get("general", []))
            candidate_indices = candidate_indices.intersection(domain_indices) if domain_indices else candidate_indices

        # Filter by rule types
        if rule_types:
            type_indices = set()
            for rt in rule_types:
                type_indices.update(self.rules_by_type.get(rt, []))
            candidate_indices = candidate_indices.intersection(type_indices)

        # Score and filter rules
        matched_rules = []
        for idx in candidate_indices:
            rule = self.all_rules[idx]
            score, factors = self._calculate_match_score(rule, features)

            if score >= min_score and factors:
                matched_rules.append(self._rule_to_matched(rule, score, factors))

        # Enrich with Qdrant semantic search for broader coverage
        try:
            from qdrant_rag import get_qdrant_rag
            rag = get_qdrant_rag()
            if rag.available:
                # Build a query from chart features
                planet_list = ", ".join(features["planets"][:5])
                lagna = chart_digest.get("lagna", "")
                query = f"{lagna} lagna {planet_list}"
                if topic:
                    query += f" {topic}"
                qdrant_rules = rag.search_rules(query, top_k=limit, domains=[topic] if topic else None)
                seen = {r.refined_text[:80] for r in matched_rules}
                for qr in qdrant_rules:
                    if qr.text[:80] not in seen:
                        matched_rules.append(MatchedRule(
                            rule_hash=qr.text[:12],
                            rule_type=qr.rule_type or "general",
                            domain=qr.domain or "general",
                            condition_text=qr.text,
                            result_text="",
                            refined_text=qr.text,
                            classical_reference=qr.classical_reference,
                            nature="mixed",
                            llm_confidence=qr.confidence,
                            match_score=qr.score * 0.8,  # Slightly lower than index matches
                            matched_factors=[f"Qdrant semantic: {qr.source}"],
                        ))
                        seen.add(qr.text[:80])
        except Exception:
            pass

        # Sort by score and return top N
        matched_rules.sort(key=lambda r: (-r.match_score, -r.llm_confidence))
        return matched_rules[:limit]

    def get_rules_for_bhava(self, chart_digest: Dict, house: int) -> BhavaRules:
        """
        Get 8-layer rules for a specific bhava.

        Layers:
        1. House lord placement rules
        2. Planets IN this house
        3. Aspects ON this house
        4. Dignity of house lord
        5. Avastha rules
        6. Nadi combination rules
        7. Yoga rules involving this house

        Args:
            chart_digest: Chart data
            house: House number (1-12)

        Returns:
            BhavaRules object with all 8 layers
        """
        features = self._get_chart_features(chart_digest)
        lagna = features.get("lagna", "Aries")

        # Calculate house sign and lord
        sign_idx = (SIGNS.index(lagna) + house - 1) % 12 if lagna in SIGNS else house - 1
        house_sign = SIGNS[sign_idx]
        house_lord = SIGN_LORDS.get(house_sign, "")

        # Get lord's position
        lord_data = features["planets"].get(house_lord, {})
        lord_house = lord_data.get("house", 0)
        lord_sign = lord_data.get("sign", "")

        bhava_rules = BhavaRules(
            house=house,
            house_lord=house_lord,
            house_lord_position=lord_house
        )

        # Layer 1: House lord placement rules
        for idx in self.rules_by_type.get("house_lord", []):
            rule = self.all_rules[idx]
            rule_hash = rule.get("rule_hash", "")
            condition = rule.get("condition", {})
            desc = condition.get("description", str(condition)).lower()

            # Parse rule_hash formats:
            # 1. "Xth_lord_in_Yth" (e.g., "7th_lord_in_1st")
            # 2. "lord_X_Y" (e.g., "lord_7_4")
            match = re.match(r"(\d+)(?:st|nd|rd|th)?_lord_in_(\d+)(?:st|nd|rd|th)?", rule_hash)
            if not match:
                match = re.match(r"lord_(\d+)_(\d+)", rule_hash)

            if match:
                rule_house = int(match.group(1))
                rule_placement = int(match.group(2))

                # This rule applies if:
                # - It's about THIS house (house) and lord is in rule_placement (must match lord_house)
                # - OR it's about a house whose lord is in THIS house
                if rule_house == house and rule_placement == lord_house:
                    factors = [f"{house}th lord {house_lord} in {lord_house}th house"]
                    bhava_rules.lord_placement_rules.append(
                        self._rule_to_matched(rule, 0.9, factors)
                    )
                elif rule_placement == house:
                    # Some other house's lord is in THIS house
                    other_sign_idx = (SIGNS.index(lagna) + rule_house - 1) % 12 if lagna in SIGNS else rule_house - 1
                    other_house_lord = SIGN_LORDS.get(SIGNS[other_sign_idx], "")
                    other_lord_house = features["planets"].get(other_house_lord, {}).get("house", 0)
                    if other_lord_house == house:
                        factors = [f"{rule_house}th lord {other_house_lord} in {house}th house"]
                        bhava_rules.lord_placement_rules.append(
                            self._rule_to_matched(rule, 0.85, factors)
                        )
            else:
                # Fallback to text matching
                if f"{house}th lord" in desc or f"{house} lord" in desc:
                    if lord_house and (str(lord_house) in desc or f"{lord_house}th" in desc):
                        factors = [f"{house}th lord {house_lord} in {lord_house}th"]
                        bhava_rules.lord_placement_rules.append(
                            self._rule_to_matched(rule, 0.7, factors)
                        )

        # Layer 2: Planets in this house
        planets_in_house = features["houses"].get(house, [])
        for planet in planets_in_house:
            for idx in self.rules_by_type.get("planet_placement", []):
                rule = self.all_rules[idx]
                condition = rule.get("condition", {})
                planets = condition.get("planets", [])
                houses = condition.get("houses", [])

                if planet in planets and house in houses:
                    score, factors = self._calculate_match_score(rule, features)
                    factors.append(f"{planet} in {house}th house")
                    bhava_rules.planets_in_house_rules.append(
                        self._rule_to_matched(rule, min(score + 0.4, 1.0), factors)
                    )

        # Layer 3: Aspect rules (planets aspecting this house)
        for idx in self.rules_by_type.get("aspect", []):
            rule = self.all_rules[idx]
            condition = rule.get("condition", {})
            desc = condition.get("description", "").lower()

            # Check if any planet aspects this house
            for planet in features["planets"]:
                planet_house = features["planets"][planet].get("house", 0)
                # Simple aspect check (full aspects)
                aspects_house = False
                if planet == "Mars" and planet_house in [(house - 4) % 12 or 12, (house - 8) % 12 or 12]:
                    aspects_house = True
                elif planet == "Jupiter" and planet_house in [(house - 5) % 12 or 12, (house - 9) % 12 or 12]:
                    aspects_house = True
                elif planet == "Saturn" and planet_house in [(house - 3) % 12 or 12, (house - 10) % 12 or 12]:
                    aspects_house = True
                elif planet_house == (house - 7) % 12 or (planet_house == house - 7):  # 7th aspect
                    aspects_house = True

                if aspects_house and planet.lower() in desc:
                    score, factors = self._calculate_match_score(rule, features)
                    factors.append(f"{planet} aspects {house}th house")
                    bhava_rules.aspect_rules.append(
                        self._rule_to_matched(rule, min(score + 0.2, 1.0), factors)
                    )

        # Layer 4: Dignity of house lord
        for idx in self.rules_by_type.get("planet_in_sign", []):
            rule = self.all_rules[idx]
            condition = rule.get("condition", {})
            planets = condition.get("planets", [])

            if house_lord in planets:
                score, factors = self._calculate_match_score(rule, features)
                if lord_sign:
                    factors.append(f"{house_lord} in {lord_sign}")
                    bhava_rules.dignity_rules.append(
                        self._rule_to_matched(rule, score, factors)
                    )

        # Layer 5: Avastha/dignity rules
        for idx in self.rules_by_type.get("dignity", []):
            rule = self.all_rules[idx]
            condition = rule.get("condition", {})
            planets = condition.get("planets", [])

            # Check for planets in this house or house lord
            relevant_planets = planets_in_house + [house_lord]
            if any(p in planets for p in relevant_planets):
                score, factors = self._calculate_match_score(rule, features)
                if score > 0:
                    bhava_rules.avastha_rules.append(
                        self._rule_to_matched(rule, score, factors)
                    )

        # Layer 6: Nadi combination rules
        for idx in self.rules_by_type.get("nadi", []):
            rule = self.all_rules[idx]
            score, factors = self._calculate_match_score(rule, features)

            if score >= 0.3:
                # Check if rule involves planets in this house
                condition = rule.get("condition", {})
                planets = condition.get("planets", [])
                if any(p in planets_in_house for p in planets):
                    factors.append(f"Nadi rule for house {house}")
                    bhava_rules.nadi_rules.append(
                        self._rule_to_matched(rule, score, factors)
                    )

        # Layer 7: Yoga rules involving this house
        for idx in self.rules_by_type.get("yoga", []):
            rule = self.all_rules[idx]
            condition = rule.get("condition", {})
            houses = condition.get("houses", [])
            desc = condition.get("description", "").lower()

            if house in houses or f"{house}th" in desc:
                score, factors = self._calculate_match_score(rule, features)
                if score > 0:
                    factors.append(f"Yoga involving {house}th house")
                    bhava_rules.yoga_rules.append(
                        self._rule_to_matched(rule, score, factors)
                    )

        return bhava_rules

    def get_rules_for_question(
        self,
        chart_digest: Dict,
        question: str,
        temporal: str = None
    ) -> List[MatchedRule]:
        """
        Get rules relevant to a user question with temporal awareness.

        Args:
            chart_digest: Chart data
            question: User's question text
            temporal: PAST, PRESENT, or FUTURE (auto-detected if None)

        Returns:
            List of MatchedRule objects relevant to the question
        """
        # Auto-detect temporal if not provided
        if temporal is None:
            temporal = self._classify_temporal(question)

        # Extract topic from question
        topic = self._extract_topic(question)

        # Select rule types based on temporal context
        if temporal == "PAST":
            rule_types = ["event_house_mapping", "dasha", "timing", "house_lord", "planet_placement"]
        elif temporal == "PRESENT":
            rule_types = ["transit", "dasha", "planet_placement", "yoga", "dignity"]
        else:  # FUTURE
            rule_types = ["timing", "dasha", "transit", "yoga", "house_lord"]

        # Get matched rules
        rules = self.get_rules_for_chart(
            chart_digest,
            topic=topic,
            rule_types=rule_types,
            min_score=0.15,
            limit=15
        )

        # Also add topic-specific rules
        topic_rules = self.get_rules_for_chart(
            chart_digest,
            topic=topic,
            min_score=0.2,
            limit=10
        )

        # Merge and deduplicate
        seen = set()
        merged = []
        for r in rules + topic_rules:
            if r.rule_hash not in seen:
                seen.add(r.rule_hash)
                merged.append(r)

        # Re-sort by match score
        merged.sort(key=lambda r: -r.match_score)
        return merged[:20]

    def _classify_temporal(self, question: str) -> str:
        """Classify question as PAST, PRESENT, or FUTURE."""
        q_lower = question.lower()

        past_score = sum(1 for kw in PAST_KEYWORDS if kw in q_lower)
        present_score = sum(1 for kw in PRESENT_KEYWORDS if kw in q_lower)
        future_score = sum(1 for kw in FUTURE_KEYWORDS if kw in q_lower)

        if past_score > present_score and past_score > future_score:
            return "PAST"
        elif present_score > future_score:
            return "PRESENT"
        else:
            return "FUTURE"  # Default to future for predictions

    def _extract_topic(self, question: str) -> str:
        """Extract topic from question text."""
        q_lower = question.lower()

        topic_keywords = {
            "career": ["job", "career", "work", "profession", "business", "promotion", "boss"],
            "marriage": ["marriage", "marry", "spouse", "husband", "wife", "wedding", "relationship", "partner"],
            "wealth": ["money", "wealth", "financial", "income", "earnings", "rich", "property"],
            "health": ["health", "illness", "disease", "sick", "medical", "body"],
            "children": ["child", "children", "baby", "son", "daughter", "pregnancy", "kids"],
            "education": ["education", "study", "exam", "degree", "learning", "school", "college"],
            "travel": ["travel", "abroad", "foreign", "journey", "trip", "relocation"],
            "spiritual": ["spiritual", "meditation", "religious", "moksha", "liberation"],
        }

        for topic, keywords in topic_keywords.items():
            if any(kw in q_lower for kw in keywords):
                return topic

        return "general"

    def get_rules_by_type(self, rule_type: str, limit: int = 50) -> List[Dict]:
        """Get all rules of a specific type."""
        indices = self.rules_by_type.get(rule_type, [])
        return [self.all_rules[i] for i in indices[:limit]]

    def get_rules_by_domain(self, domain: str, limit: int = 50) -> List[Dict]:
        """Get all rules of a specific domain."""
        indices = self.rules_by_domain.get(domain.lower(), [])
        return [self.all_rules[i] for i in indices[:limit]]

    def search_rules(self, query: str, limit: int = 10) -> List[MatchedRule]:
        """Search rules by keyword + Qdrant semantic search."""
        query_lower = query.lower()
        results = []

        # 1. Keyword search on loaded rules
        for idx, rule in enumerate(self.all_rules):
            condition = rule.get("condition", {})
            result = rule.get("result", {})
            refined = rule.get("refined_text", "")

            text = " ".join([
                condition.get("description", str(condition)) if isinstance(condition, dict) else str(condition),
                result.get("description", str(result)) if isinstance(result, dict) else str(result),
                refined
            ]).lower()

            if query_lower in text:
                score = 0.5 + (text.count(query_lower) * 0.1)
                results.append(self._rule_to_matched(rule, min(score, 1.0), [f"Matched: {query}"]))

        # 2. Qdrant semantic search (finds rules keyword search misses)
        try:
            from qdrant_rag import get_qdrant_rag
            rag = get_qdrant_rag()
            if rag.available:
                qdrant_results = rag.search_rules(query, top_k=limit)
                seen_texts = {r.refined_text[:100] for r in results}
                for qr in qdrant_results:
                    if qr.text[:100] not in seen_texts:
                        results.append(MatchedRule(
                            rule_hash=qr.text[:12],
                            rule_type=qr.rule_type or "general",
                            domain=qr.domain or "general",
                            condition_text=qr.text,
                            result_text=qr.result if hasattr(qr, 'result') else "",
                            refined_text=qr.text,
                            classical_reference=qr.classical_reference,
                            nature="mixed",
                            llm_confidence=qr.confidence,
                            match_score=qr.score,
                            matched_factors=[f"Semantic match (Qdrant): {qr.source}"],
                        ))
                        seen_texts.add(qr.text[:100])
        except Exception:
            pass  # Qdrant is optional

        results.sort(key=lambda r: -r.match_score)
        return results[:limit]

    def get_stats(self) -> Dict:
        """Get statistics about loaded rules."""
        return {
            "total_rules": len(self.all_rules),
            "rule_types": {rt: len(indices) for rt, indices in self.rules_by_type.items()},
            "domains": {d: len(indices) for d, indices in self.rules_by_domain.items()},
            "indexed_planets": list(self.rules_by_planet.keys()),
            "indexed_houses": list(self.rules_by_house.keys())
        }


# Singleton accessor
def get_rule_retriever() -> RuleRetriever:
    """Get the RuleRetriever singleton instance."""
    return RuleRetriever()


# Test function
if __name__ == "__main__":
    retriever = get_rule_retriever()
    stats = retriever.get_stats()
    print(f"\n=== Rule Retriever Stats ===")
    print(f"Total rules: {stats['total_rules']}")
    print(f"\nRule types:")
    for rt, count in sorted(stats['rule_types'].items(), key=lambda x: -x[1]):
        print(f"  {rt}: {count}")

    # Test with sample chart
    sample_chart = {
        "lagna": "Cancer",
        "planets": {
            "Sun": {"sign": "Aries", "house": 10, "degree": 15.5},
            "Moon": {"sign": "Taurus", "house": 11, "degree": 8.2},
            "Mars": {"sign": "Capricorn", "house": 7, "degree": 22.1},
            "Venus": {"sign": "Pisces", "house": 9, "degree": 18.4},
            "Jupiter": {"sign": "Cancer", "house": 1, "degree": 12.3},
            "Saturn": {"sign": "Libra", "house": 4, "degree": 25.0}
        },
        "active_dasha": {"maha_dasha": "Saturn", "antar_dasha": "Venus"},
        "yogas": [{"name": "Gajakesari"}]
    }

    print(f"\n=== Chart Match Test ===")
    rules = retriever.get_rules_for_chart(sample_chart, topic="career", limit=5)
    for r in rules:
        print(f"  [{r.match_score:.2f}] {r.refined_text[:80]}... ({r.classical_reference})")

    print(f"\n=== Bhava Test (7th house) ===")
    bhava = retriever.get_rules_for_bhava(sample_chart, 7)
    print(f"  House lord: {bhava.house_lord} in {bhava.house_lord_position}th")
    print(f"  Lord placement rules: {len(bhava.lord_placement_rules)}")
    print(f"  Planets in house rules: {len(bhava.planets_in_house_rules)}")
    for r in bhava.top_rules(3):
        print(f"    [{r.match_score:.2f}] {r.refined_text[:60]}...")
