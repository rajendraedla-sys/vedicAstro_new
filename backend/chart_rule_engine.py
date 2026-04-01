"""
Chart Rule Engine - Real-time Analysis of Birth Charts Against Knowledge Base
==============================================================================
Scans 20K+ extracted rules and provides personalized insights based on:
- Natal chart positions (planets in signs/houses)
- Navamsa chart
- Nakshatra placements
- User confirmations from Nadi session

Optimized for speed with pre-indexed lookups.
"""

import json
import time
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set
from dataclasses import dataclass, field
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

# Astrological constants
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

# House lordships
SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}

# Exaltation/Debilitation
EXALTATION = {"Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn", "Mercury": "Virgo",
              "Jupiter": "Cancer", "Venus": "Pisces", "Saturn": "Libra"}
DEBILITATION = {"Sun": "Libra", "Moon": "Scorpio", "Mars": "Cancer", "Mercury": "Pisces",
                "Jupiter": "Capricorn", "Venus": "Virgo", "Saturn": "Aries"}


@dataclass
class ChartFeature:
    """A single feature extracted from a chart."""
    feature_type: str  # planet_sign, planet_house, planet_nakshatra, house_lord, yoga, aspect
    entities: List[str]  # planets, houses, signs involved
    description: str
    strength: float = 1.0  # 0-1, higher = more significant


@dataclass
class RuleMatch:
    """A rule that matches the chart."""
    rule_id: str
    rule_text: str
    condition: str
    result: str
    source: str
    page: int
    confidence: float
    match_score: float  # How well it matches the chart
    matched_features: List[str]  # What chart features triggered this match
    rule_type: str


@dataclass
class ChartAnalysis:
    """Complete analysis of a chart against the knowledge base."""
    chart_features: List[ChartFeature]
    matched_rules: List[RuleMatch]
    yoga_indicators: List[Dict]
    timing_insights: List[Dict]
    house_analysis: Dict[int, List[RuleMatch]]
    planet_analysis: Dict[str, List[RuleMatch]]
    confidence_score: float
    scan_time_ms: float
    total_rules_scanned: int
    rules_matched: int


class ChartRuleEngine:
    """
    High-performance rule matching engine for birth charts.
    Pre-indexes rules for O(1) lookups by planet, house, sign, nakshatra.
    """

    def __init__(self, knowledge_dir: str = None):
        self.knowledge_dir = Path(knowledge_dir) if knowledge_dir else Path(__file__).parent / "extracted_knowledge"

        # All rules
        self.all_rules: List[Dict] = []

        # Pre-indexed lookups for fast retrieval
        self.rules_by_planet: Dict[str, List[int]] = defaultdict(list)
        self.rules_by_house: Dict[int, List[int]] = defaultdict(list)
        self.rules_by_sign: Dict[str, List[int]] = defaultdict(list)
        self.rules_by_type: Dict[str, List[int]] = defaultdict(list)
        self.rules_by_nakshatra: Dict[str, List[int]] = defaultdict(list)

        # Yoga patterns for quick matching
        self.yoga_patterns: List[Dict] = []

        # Load and index
        self._load_rules()
        self._build_indexes()

        logger.info(f"ChartRuleEngine initialized with {len(self.all_rules)} rules")

    def _load_rules(self):
        """Load all rules from extracted knowledge."""
        # Load extracted rules
        extracted_file = self.knowledge_dir / "extracted_rules.json"
        if extracted_file.exists():
            with open(extracted_file, "r", encoding="utf-8") as f:
                self.all_rules.extend(json.load(f))

        # Load mined rules
        mined_file = self.knowledge_dir / "mined_rules.json"
        if mined_file.exists():
            with open(mined_file, "r", encoding="utf-8") as f:
                mined = json.load(f)
                # Convert mined rules to same format
                for rule in mined:
                    self.all_rules.append({
                        "rule_id": rule.get("rule_id", ""),
                        "source_doc": rule.get("source_document", ""),
                        "source_page": rule.get("source_page", 0),
                        "rule_type": rule.get("rule_type", "general"),
                        "condition": rule.get("condition", ""),
                        "result": rule.get("result", ""),
                        "confidence": rule.get("confidence", 0.5),
                        "planets_involved": rule.get("planets", []),
                        "houses_involved": rule.get("houses", []),
                        "signs_involved": rule.get("signs", []),
                        "raw_text": rule.get("raw_text", rule.get("rule_text", ""))
                    })

        logger.info(f"Loaded {len(self.all_rules)} total rules")

    def _build_indexes(self):
        """Build inverted indexes for fast lookup."""
        for idx, rule in enumerate(self.all_rules):
            # Index by planet
            planets = rule.get("planets_involved", [])
            if not planets:
                # Try to extract from condition/result text
                text = f"{rule.get('condition', '')} {rule.get('result', '')} {rule.get('raw_text', '')}".lower()
                for planet in PLANETS:
                    if planet.lower() in text:
                        planets.append(planet)

            for planet in planets:
                self.rules_by_planet[planet.lower()].append(idx)

            # Index by house
            houses = rule.get("houses_involved", [])
            for house in houses:
                if isinstance(house, int) and 1 <= house <= 12:
                    self.rules_by_house[house].append(idx)

            # Index by sign
            signs = rule.get("signs_involved", [])
            if not signs:
                text = f"{rule.get('condition', '')} {rule.get('result', '')}".lower()
                for sign in SIGNS:
                    if sign.lower() in text:
                        signs.append(sign)

            for sign in signs:
                self.rules_by_sign[sign.lower()].append(idx)

            # Index by type
            rule_type = rule.get("rule_type", "general")
            self.rules_by_type[rule_type].append(idx)

            # Index by nakshatra
            text = f"{rule.get('condition', '')} {rule.get('result', '')} {rule.get('raw_text', '')}".lower()
            for nak in NAKSHATRAS:
                if nak.lower() in text:
                    self.rules_by_nakshatra[nak.lower()].append(idx)

        # Log index stats
        logger.info(f"Index stats: {len(self.rules_by_planet)} planets, "
                   f"{len(self.rules_by_house)} houses, {len(self.rules_by_sign)} signs")

    def extract_chart_features(self, chart_digest: Dict) -> List[ChartFeature]:
        """Extract all relevant features from a chart for rule matching."""
        features = []

        planets_data = chart_digest.get("planets", {})
        lagna = chart_digest.get("lagna", "")
        lagna_degree = chart_digest.get("lagna_degree", 0)

        # 1. Planet in Sign features
        for planet, data in planets_data.items():
            if isinstance(data, dict):
                sign = data.get("sign", "")
                house = data.get("house", 0)
                degree = data.get("degree", 0)
                nakshatra = data.get("nakshatra", "")
                retro = data.get("retro", False)

                if sign:
                    # Planet in Sign
                    features.append(ChartFeature(
                        feature_type="planet_sign",
                        entities=[planet, sign],
                        description=f"{planet} in {sign}",
                        strength=1.0
                    ))

                    # Check exaltation/debilitation
                    if EXALTATION.get(planet) == sign:
                        features.append(ChartFeature(
                            feature_type="dignity",
                            entities=[planet, "exalted"],
                            description=f"{planet} exalted in {sign}",
                            strength=1.5
                        ))
                    elif DEBILITATION.get(planet) == sign:
                        features.append(ChartFeature(
                            feature_type="dignity",
                            entities=[planet, "debilitated"],
                            description=f"{planet} debilitated in {sign}",
                            strength=1.3
                        ))

                    # Own sign
                    if SIGN_LORDS.get(sign) == planet:
                        features.append(ChartFeature(
                            feature_type="dignity",
                            entities=[planet, "own_sign"],
                            description=f"{planet} in own sign {sign}",
                            strength=1.2
                        ))

                if house:
                    # Planet in House
                    features.append(ChartFeature(
                        feature_type="planet_house",
                        entities=[planet, str(house)],
                        description=f"{planet} in {house}th house",
                        strength=1.0
                    ))

                if nakshatra:
                    # Planet in Nakshatra
                    features.append(ChartFeature(
                        feature_type="planet_nakshatra",
                        entities=[planet, nakshatra],
                        description=f"{planet} in {nakshatra} nakshatra",
                        strength=0.9
                    ))

                if retro:
                    features.append(ChartFeature(
                        feature_type="retrograde",
                        entities=[planet],
                        description=f"{planet} retrograde",
                        strength=1.1
                    ))

        # 2. Lagna/Ascendant features
        if lagna:
            features.append(ChartFeature(
                feature_type="lagna",
                entities=[lagna],
                description=f"Lagna in {lagna}",
                strength=1.5
            ))

            # Lagna lord
            lagna_lord = SIGN_LORDS.get(lagna, "")
            if lagna_lord and lagna_lord in planets_data:
                lord_data = planets_data[lagna_lord]
                if isinstance(lord_data, dict):
                    lord_house = lord_data.get("house", 0)
                    features.append(ChartFeature(
                        feature_type="house_lord",
                        entities=["1", lagna_lord, str(lord_house)],
                        description=f"1st lord {lagna_lord} in {lord_house}th house",
                        strength=1.3
                    ))

        # 3. House lord positions
        sign_order = SIGNS.copy()
        lagna_idx = sign_order.index(lagna) if lagna in sign_order else 0

        for house_num in range(1, 13):
            house_sign_idx = (lagna_idx + house_num - 1) % 12
            house_sign = sign_order[house_sign_idx]
            house_lord = SIGN_LORDS.get(house_sign, "")

            if house_lord and house_lord in planets_data:
                lord_data = planets_data[house_lord]
                if isinstance(lord_data, dict):
                    lord_house = lord_data.get("house", 0)
                    if lord_house:
                        features.append(ChartFeature(
                            feature_type="house_lord",
                            entities=[str(house_num), house_lord, str(lord_house)],
                            description=f"{house_num}th lord {house_lord} in {lord_house}th house",
                            strength=1.0
                        ))

        # 4. Conjunctions (planets in same sign)
        sign_planets: Dict[str, List[str]] = defaultdict(list)
        for planet, data in planets_data.items():
            if isinstance(data, dict):
                sign = data.get("sign", "")
                if sign:
                    sign_planets[sign].append(planet)

        for sign, planets in sign_planets.items():
            if len(planets) >= 2:
                for i in range(len(planets)):
                    for j in range(i + 1, len(planets)):
                        features.append(ChartFeature(
                            feature_type="conjunction",
                            entities=[planets[i], planets[j]],
                            description=f"{planets[i]}-{planets[j]} conjunction in {sign}",
                            strength=1.2
                        ))

        return features

    def _get_relevant_rule_indices(self, features: List[ChartFeature]) -> Set[int]:
        """Get indices of potentially relevant rules based on chart features."""
        relevant = set()

        for feature in features:
            if feature.feature_type in ["planet_sign", "planet_house", "planet_nakshatra", "dignity", "retrograde"]:
                for entity in feature.entities:
                    entity_lower = entity.lower()
                    # Check planets
                    if entity_lower in [p.lower() for p in PLANETS]:
                        relevant.update(self.rules_by_planet.get(entity_lower, []))
                    # Check houses
                    if entity.isdigit():
                        house_num = int(entity)
                        if 1 <= house_num <= 12:
                            relevant.update(self.rules_by_house.get(house_num, []))
                    # Check signs
                    if entity_lower in [s.lower() for s in SIGNS]:
                        relevant.update(self.rules_by_sign.get(entity_lower, []))

            elif feature.feature_type == "house_lord":
                # house_num, lord_planet, placed_house
                if len(feature.entities) >= 3:
                    house_num = int(feature.entities[0]) if feature.entities[0].isdigit() else 0
                    lord = feature.entities[1]
                    placed = int(feature.entities[2]) if feature.entities[2].isdigit() else 0

                    if house_num:
                        relevant.update(self.rules_by_house.get(house_num, []))
                    if placed:
                        relevant.update(self.rules_by_house.get(placed, []))
                    if lord:
                        relevant.update(self.rules_by_planet.get(lord.lower(), []))

            elif feature.feature_type == "conjunction":
                for planet in feature.entities:
                    relevant.update(self.rules_by_planet.get(planet.lower(), []))

            elif feature.feature_type == "lagna":
                sign = feature.entities[0] if feature.entities else ""
                if sign:
                    relevant.update(self.rules_by_sign.get(sign.lower(), []))
                relevant.update(self.rules_by_house.get(1, []))

        return relevant

    def _calculate_match_score(self, rule: Dict, features: List[ChartFeature]) -> Tuple[float, List[str]]:
        """Calculate how well a rule matches the chart features."""
        score = 0.0
        matched = []

        rule_text = f"{rule.get('condition', '')} {rule.get('result', '')} {rule.get('raw_text', '')}".lower()
        rule_planets = [p.lower() for p in rule.get("planets_involved", [])]
        rule_houses = rule.get("houses_involved", [])
        rule_signs = [s.lower() for s in rule.get("signs_involved", [])]

        for feature in features:
            feature_matched = False

            # Direct entity matching
            for entity in feature.entities:
                entity_lower = entity.lower()

                # Planet match
                if entity_lower in rule_planets or entity_lower in rule_text:
                    if entity_lower in [p.lower() for p in PLANETS]:
                        score += 0.3 * feature.strength
                        feature_matched = True

                # House match
                if entity.isdigit():
                    house_num = int(entity)
                    if house_num in rule_houses:
                        score += 0.3 * feature.strength
                        feature_matched = True
                    # Check text patterns like "7th house", "7th bhava"
                    if f"{house_num}th" in rule_text or f"house {house_num}" in rule_text:
                        score += 0.2 * feature.strength
                        feature_matched = True

                # Sign match
                if entity_lower in rule_signs or entity_lower in rule_text:
                    if entity_lower in [s.lower() for s in SIGNS]:
                        score += 0.2 * feature.strength
                        feature_matched = True

            # Feature type specific matching
            if feature.feature_type == "conjunction" and "conjunction" in rule_text:
                score += 0.3 * feature.strength
                feature_matched = True

            if feature.feature_type == "dignity":
                if "exalt" in rule_text and "exalted" in feature.description.lower():
                    score += 0.4 * feature.strength
                    feature_matched = True
                if "debilit" in rule_text and "debilitated" in feature.description.lower():
                    score += 0.4 * feature.strength
                    feature_matched = True

            if feature.feature_type == "retrograde" and ("retro" in rule_text or "vakri" in rule_text):
                score += 0.3 * feature.strength
                feature_matched = True

            if feature.feature_type == "house_lord" and "lord" in rule_text:
                score += 0.2 * feature.strength
                feature_matched = True

            if feature_matched:
                matched.append(feature.description)

        # Normalize score
        score = min(score, 1.0)

        return score, matched

    def analyze_chart(self, chart_digest: Dict,
                      navamsa_digest: Dict = None,
                      confirmed_events: List[Dict] = None,
                      min_score: float = 0.2,
                      max_rules: int = 100) -> ChartAnalysis:
        """
        Perform comprehensive chart analysis against the knowledge base.

        Args:
            chart_digest: Main birth chart data
            navamsa_digest: Optional navamsa chart data
            confirmed_events: User-confirmed life events for context
            min_score: Minimum match score to include (0-1)
            max_rules: Maximum rules to return

        Returns:
            ChartAnalysis with all matched rules and insights
        """
        start_time = time.time()

        # Extract features from main chart
        features = self.extract_chart_features(chart_digest)

        # Add navamsa features if provided
        if navamsa_digest:
            navamsa_features = self.extract_chart_features(navamsa_digest)
            for f in navamsa_features:
                f.description = f"[Navamsa] {f.description}"
                f.strength *= 0.8  # Slightly lower weight for navamsa
            features.extend(navamsa_features)

        # Get relevant rule indices
        relevant_indices = self._get_relevant_rule_indices(features)

        # Score and match rules
        matched_rules: List[RuleMatch] = []
        house_analysis: Dict[int, List[RuleMatch]] = defaultdict(list)
        planet_analysis: Dict[str, List[RuleMatch]] = defaultdict(list)

        for idx in relevant_indices:
            rule = self.all_rules[idx]
            score, matched_features = self._calculate_match_score(rule, features)

            if score >= min_score and matched_features:
                match = RuleMatch(
                    rule_id=rule.get("rule_id", f"rule_{idx}"),
                    rule_text=rule.get("raw_text", "")[:500],
                    condition=rule.get("condition", ""),
                    result=rule.get("result", ""),
                    source=rule.get("source_doc", "unknown"),
                    page=rule.get("source_page", 0),
                    confidence=rule.get("confidence", 0.5),
                    match_score=score,
                    matched_features=matched_features,
                    rule_type=rule.get("rule_type", "general")
                )
                matched_rules.append(match)

                # Categorize by house
                for house in rule.get("houses_involved", []):
                    if isinstance(house, int) and 1 <= house <= 12:
                        house_analysis[house].append(match)

                # Categorize by planet
                for planet in rule.get("planets_involved", []):
                    planet_analysis[planet].append(match)

        # Sort by match score
        matched_rules.sort(key=lambda x: (-x.match_score, -x.confidence))
        matched_rules = matched_rules[:max_rules]

        # Extract yoga indicators
        yoga_indicators = []
        for match in matched_rules:
            if match.rule_type == "yoga" or "yoga" in match.rule_text.lower():
                yoga_indicators.append({
                    "name": match.condition,
                    "result": match.result,
                    "source": match.source,
                    "score": match.match_score
                })

        # Extract timing insights
        timing_insights = []
        for match in matched_rules:
            if match.rule_type == "timing" or "dasha" in match.rule_text.lower():
                timing_insights.append({
                    "condition": match.condition,
                    "result": match.result,
                    "source": match.source,
                    "score": match.match_score
                })

        # Calculate overall confidence
        if matched_rules:
            avg_score = sum(m.match_score for m in matched_rules[:20]) / min(20, len(matched_rules))
            confidence = avg_score * 0.8 + 0.2 * min(len(matched_rules) / 50, 1.0)
        else:
            confidence = 0.0

        scan_time = (time.time() - start_time) * 1000

        return ChartAnalysis(
            chart_features=features,
            matched_rules=matched_rules,
            yoga_indicators=yoga_indicators[:20],
            timing_insights=timing_insights[:20],
            house_analysis=dict(house_analysis),
            planet_analysis=dict(planet_analysis),
            confidence_score=confidence,
            scan_time_ms=scan_time,
            total_rules_scanned=len(relevant_indices),
            rules_matched=len(matched_rules)
        )

    def get_predictions_for_event_type(self, chart_digest: Dict, event_type: str) -> List[RuleMatch]:
        """Get rules relevant to a specific event type (marriage, career, children, etc.)."""
        event_keywords = {
            "marriage": ["marriage", "spouse", "wife", "husband", "7th house", "vivah", "kalatra"],
            "career": ["career", "profession", "job", "10th house", "karma", "work", "business"],
            "children": ["children", "progeny", "son", "daughter", "5th house", "putra", "santana"],
            "health": ["health", "disease", "illness", "6th house", "8th house", "longevity"],
            "education": ["education", "study", "learning", "4th house", "5th house", "vidya"],
            "wealth": ["wealth", "money", "finance", "2nd house", "11th house", "dhana"],
            "foreign": ["foreign", "abroad", "travel", "12th house", "9th house"],
        }

        keywords = event_keywords.get(event_type.lower(), [event_type.lower()])

        # Get base analysis
        analysis = self.analyze_chart(chart_digest, min_score=0.1, max_rules=200)

        # Filter rules containing event keywords
        relevant = []
        for match in analysis.matched_rules:
            text = f"{match.condition} {match.result} {match.rule_text}".lower()
            if any(kw in text for kw in keywords):
                relevant.append(match)

        return relevant[:30]


# Singleton instance for API use
_engine_instance: Optional[ChartRuleEngine] = None

def get_chart_rule_engine() -> ChartRuleEngine:
    """Get or create the chart rule engine singleton."""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = ChartRuleEngine()
    return _engine_instance


def analyze_chart_with_rules(chart_digest: Dict,
                              navamsa_digest: Dict = None,
                              confirmed_events: List[Dict] = None) -> Dict:
    """
    Main API function to analyze a chart against the knowledge base.
    Returns a dictionary suitable for JSON response.
    """
    engine = get_chart_rule_engine()
    analysis = engine.analyze_chart(chart_digest, navamsa_digest, confirmed_events)

    return {
        "scan_time_ms": analysis.scan_time_ms,
        "total_rules_scanned": analysis.total_rules_scanned,
        "rules_matched": analysis.rules_matched,
        "confidence_score": analysis.confidence_score,
        "features_extracted": len(analysis.chart_features),
        "chart_features": [
            {"type": f.feature_type, "description": f.description, "strength": f.strength}
            for f in analysis.chart_features[:30]
        ],
        "top_rules": [
            {
                "condition": m.condition,
                "result": m.result,
                "source": m.source,
                "page": m.page,
                "match_score": m.match_score,
                "confidence": m.confidence,
                "matched_features": m.matched_features,
                "rule_type": m.rule_type
            }
            for m in analysis.matched_rules[:50]
        ],
        "yoga_indicators": analysis.yoga_indicators,
        "timing_insights": analysis.timing_insights,
        "house_summary": {
            str(h): len(rules) for h, rules in analysis.house_analysis.items()
        },
        "planet_summary": {
            p: len(rules) for p, rules in analysis.planet_analysis.items()
        }
    }


if __name__ == "__main__":
    # Test with sample chart
    sample_chart = {
        "lagna": "Cancer",
        "planets": {
            "Sun": {"sign": "Aries", "house": 10, "degree": 15.5, "nakshatra": "Bharani"},
            "Moon": {"sign": "Taurus", "house": 11, "degree": 8.2, "nakshatra": "Rohini"},
            "Mars": {"sign": "Capricorn", "house": 7, "degree": 22.1, "nakshatra": "Shravana"},
            "Mercury": {"sign": "Pisces", "house": 9, "degree": 5.8, "nakshatra": "Uttara Bhadrapada"},
            "Jupiter": {"sign": "Cancer", "house": 1, "degree": 12.3, "nakshatra": "Pushya"},
            "Venus": {"sign": "Pisces", "house": 9, "degree": 18.4, "nakshatra": "Revati"},
            "Saturn": {"sign": "Libra", "house": 4, "degree": 25.0, "nakshatra": "Vishakha"},
            "Rahu": {"sign": "Gemini", "house": 12, "degree": 10.5, "nakshatra": "Ardra"},
            "Ketu": {"sign": "Sagittarius", "house": 6, "degree": 10.5, "nakshatra": "Mula"}
        }
    }

    result = analyze_chart_with_rules(sample_chart)

    print(f"\n=== Chart Analysis Results ===")
    print(f"Scan time: {result['scan_time_ms']:.2f} ms")
    print(f"Rules scanned: {result['total_rules_scanned']}")
    print(f"Rules matched: {result['rules_matched']}")
    print(f"Confidence: {result['confidence_score']:.2%}")
    print(f"\nTop 5 Features:")
    for f in result['chart_features'][:5]:
        print(f"  - {f['description']} (strength: {f['strength']})")
    print(f"\nTop 5 Matched Rules:")
    for r in result['top_rules'][:5]:
        print(f"  - {r['condition']} -> {r['result'][:60]}...")
        print(f"    Source: {r['source']}, Score: {r['match_score']:.2f}")
    print(f"\nYoga Indicators: {len(result['yoga_indicators'])}")
    for y in result['yoga_indicators'][:3]:
        print(f"  - {y['name']}: {y['result'][:50]}...")
