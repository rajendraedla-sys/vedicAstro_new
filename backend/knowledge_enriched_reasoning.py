"""
Knowledge-Enriched Astrological Reasoning Engine

This module enhances the base reasoning engine by integrating the
16,000+ extracted rules from PVR texts and classical sources.

It queries the extracted knowledge base to:
1. Find planet-in-house effects
2. Get house signification details
3. Apply timing rules
4. Identify applicable yogas
"""

import json
import os
import logging
from typing import Dict, List, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

# =============================================================================
# KNOWLEDGE BASE LOADER
# =============================================================================

class ExtractedKnowledgeBase:
    """
    Loads and indexes the extracted rules for fast lookup.
    """
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self.planet_rules = {}      # planet -> house -> [rules]
        self.house_rules = {}       # house -> [significations]
        self.yoga_rules = {}        # yoga_name -> definition
        self.timing_rules = []      # list of timing rules
        self.dasha_rules = {}       # planet -> [dasha effects]

        self._load_extracted_rules()
        self._initialized = True

    def _load_extracted_rules(self):
        """Load and index extracted rules from JSON files."""
        base_path = Path(__file__).parent / "extracted_knowledge"

        # Priority 1: Load LLM-refined rules (higher quality)
        refined_path = base_path / "refined_rules_llm.json"
        if refined_path.exists():
            try:
                with open(refined_path, encoding='utf-8') as f:
                    refined = json.load(f)
                    self._index_refined_rules(refined)
                    logger.info(f"Loaded {len(refined)} LLM-refined rules (priority)")
            except Exception as e:
                logger.error(f"Failed to load refined rules: {e}")

        # Priority 2: Load raw extracted rules
        rules_path = base_path / "extracted_rules.json"
        if rules_path.exists():
            try:
                with open(rules_path, encoding='utf-8') as f:
                    rules = json.load(f)
                    self._index_rules(rules)
                    logger.info(f"Loaded {len(rules)} extracted rules")
            except Exception as e:
                logger.error(f"Failed to load extracted rules: {e}")

        # Load knowledge graph for additional structure
        kg_path = base_path / "knowledge_graph.json"
        if kg_path.exists():
            try:
                with open(kg_path, encoding='utf-8') as f:
                    kg = json.load(f)
                    self._index_knowledge_graph(kg)
                    logger.info(f"Loaded knowledge graph with {len(kg.get('nodes', []))} nodes")
            except Exception as e:
                logger.error(f"Failed to load knowledge graph: {e}")

    def _index_rules(self, rules: List[Dict]):
        """Index rules for fast lookup."""
        seen_planet_rules = set()
        seen_house_rules = set()

        for rule in rules:
            rule_type = rule.get('rule_type', '')
            planets = rule.get('planets_involved', [])
            houses = rule.get('houses_involved', [])
            result = rule.get('result', '')
            condition = rule.get('condition', '')

            # Skip empty or garbage rules
            if len(result) < 15:
                continue

            # Index planet-in-house rules
            if planets and houses and len(result) > 20:
                for planet in planets:
                    for house in houses:
                        key = (planet, house, result[:50])
                        if key not in seen_planet_rules:
                            seen_planet_rules.add(key)
                            if planet not in self.planet_rules:
                                self.planet_rules[planet] = {}
                            if house not in self.planet_rules[planet]:
                                self.planet_rules[planet][house] = []
                            self.planet_rules[planet][house].append({
                                'condition': condition,
                                'result': result,
                                'source': rule.get('source_doc', ''),
                                'confidence': rule.get('confidence', 0.7)
                            })

            # Index house significations
            if rule_type == 'house_signification' and houses:
                for house in houses:
                    key = (house, result[:50])
                    if key not in seen_house_rules:
                        seen_house_rules.add(key)
                        if house not in self.house_rules:
                            self.house_rules[house] = []
                        self.house_rules[house].append({
                            'signification': result,
                            'source': rule.get('source_doc', ''),
                        })

            # Index yoga rules
            if rule_type == 'yoga' and len(result) > 20:
                yoga_name = condition.strip()
                if yoga_name and yoga_name not in self.yoga_rules:
                    self.yoga_rules[yoga_name] = {
                        'name': yoga_name,
                        'effect': result,
                        'planets': planets,
                        'houses': houses,
                        'source': rule.get('source_doc', '')
                    }

            # Index timing rules
            if rule_type == 'timing' and len(result) > 20:
                self.timing_rules.append({
                    'condition': condition,
                    'result': result,
                    'planets': planets,
                    'houses': houses,
                    'source': rule.get('source_doc', '')
                })

    def _index_refined_rules(self, rules: List[Dict]):
        """Index LLM-refined rules (higher quality, structured format)."""
        for rule in rules:
            rule_type = rule.get('rule_type', '')
            condition = rule.get('condition', {})
            result = rule.get('result', {})
            planets = condition.get('planets', [])
            houses = condition.get('houses', [])
            confidence = rule.get('llm_confidence', 0.8)

            # Index planet placement rules
            if rule_type == 'planet_placement' and planets and houses:
                for planet in planets:
                    for house in houses:
                        if planet not in self.planet_rules:
                            self.planet_rules[planet] = {}
                        if house not in self.planet_rules[planet]:
                            self.planet_rules[planet][house] = []
                        # Insert at beginning (higher priority)
                        self.planet_rules[planet][house].insert(0, {
                            'condition': condition.get('description', ''),
                            'result': result.get('description', ''),
                            'source': rule.get('classical_reference', ''),
                            'confidence': confidence,
                            'refined': True  # Mark as LLM-refined
                        })

            # Index house signification rules
            if rule_type == 'house_signification' and houses:
                for house in houses:
                    if house not in self.house_rules:
                        self.house_rules[house] = []
                    # Insert at beginning (higher priority)
                    self.house_rules[house].insert(0, {
                        'signification': rule.get('refined_text', result.get('description', '')),
                        'source': rule.get('classical_reference', ''),
                        'refined': True
                    })

            # Index yoga rules
            if rule_type == 'yoga':
                yoga_name = rule.get('rule_hash', condition.get('description', ''))
                self.yoga_rules[yoga_name] = {
                    'name': yoga_name,
                    'effect': result.get('description', ''),
                    'planets': planets,
                    'houses': houses,
                    'source': rule.get('classical_reference', ''),
                    'refined': True
                }

            # Index combination rules (similar to yoga)
            if rule_type == 'combination':
                combo_name = rule.get('rule_hash', condition.get('description', ''))
                self.yoga_rules[combo_name] = {
                    'name': combo_name,
                    'effect': result.get('description', ''),
                    'planets': planets,
                    'houses': houses,
                    'source': rule.get('classical_reference', ''),
                    'domain': rule.get('domain', 'general'),
                    'refined': True
                }

            # Index divisional chart rules
            if rule_type == 'divisional':
                div_chart = rule.get('divisional_chart', 'D9')
                rule_key = f"{div_chart}_{rule.get('rule_hash', '')}"
                if not hasattr(self, 'divisional_rules'):
                    self.divisional_rules = {}
                if div_chart not in self.divisional_rules:
                    self.divisional_rules[div_chart] = []
                self.divisional_rules[div_chart].append({
                    'rule_hash': rule.get('rule_hash', ''),
                    'condition': condition.get('description', ''),
                    'result': result.get('description', ''),
                    'planets': planets,
                    'domain': rule.get('domain', 'general'),
                    'source': rule.get('classical_reference', ''),
                    'refined': True
                })

            # Index dasha rules
            if rule_type == 'dasha':
                if not hasattr(self, 'dasha_timing_rules'):
                    self.dasha_timing_rules = []
                self.dasha_timing_rules.append({
                    'rule_hash': rule.get('rule_hash', ''),
                    'condition': condition.get('description', ''),
                    'result': result.get('description', ''),
                    'nature': result.get('nature', 'mixed'),
                    'source': rule.get('classical_reference', ''),
                    'refined': True
                })

            # Index aspect rules
            if rule_type == 'aspect':
                if not hasattr(self, 'aspect_rules'):
                    self.aspect_rules = []
                self.aspect_rules.append({
                    'rule_hash': rule.get('rule_hash', ''),
                    'planets': planets,
                    'condition': condition.get('description', ''),
                    'result': result.get('description', ''),
                    'source': rule.get('classical_reference', ''),
                    'refined': True
                })

            # Index house lord rules
            if rule_type == 'house_lord':
                if not hasattr(self, 'house_lord_rules'):
                    self.house_lord_rules = []
                self.house_lord_rules.append({
                    'rule_hash': rule.get('rule_hash', ''),
                    'condition': condition.get('description', ''),
                    'result': result.get('description', ''),
                    'domain': rule.get('domain', 'general'),
                    'source': rule.get('classical_reference', ''),
                    'refined': True
                })

    def _index_knowledge_graph(self, kg: Dict):
        """Extract additional knowledge from knowledge graph."""
        for node in kg.get('nodes', []):
            if node.get('node_type') == 'planet':
                planet = node.get('name')
                attrs = node.get('attributes', {})
                if planet and attrs:
                    # Store karaka info
                    karakas = attrs.get('karakas', [])
                    if karakas:
                        self.dasha_rules[planet] = {
                            'karakas': karakas,
                            'owns': attrs.get('owns', []),
                            'exalts_in': attrs.get('exalts_in'),
                            'debilitates_in': attrs.get('debilitates_in')
                        }

    def get_planet_house_effects(self, planet: str, house: int) -> List[Dict]:
        """Get effects of a planet placed in a specific house."""
        effects = []

        # Direct lookup
        if planet in self.planet_rules:
            if house in self.planet_rules[planet]:
                effects.extend(self.planet_rules[planet][house])

        return effects

    def get_house_significations(self, house: int) -> List[str]:
        """Get all significations for a house."""
        if house in self.house_rules:
            return [r['signification'] for r in self.house_rules[house]]
        return []

    def get_yoga_info(self, yoga_name: str) -> Optional[Dict]:
        """Get information about a specific yoga."""
        # Try exact match
        if yoga_name in self.yoga_rules:
            return self.yoga_rules[yoga_name]

        # Try partial match
        yoga_lower = yoga_name.lower()
        for name, info in self.yoga_rules.items():
            if yoga_lower in name.lower() or name.lower() in yoga_lower:
                return info

        return None

    def get_dasha_effects(self, planet: str) -> Dict:
        """Get dasha effects and karakas for a planet."""
        return self.dasha_rules.get(planet, {})

    def search_rules(self, query: str, limit: int = 5) -> List[Dict]:
        """Search all rules for matching content."""
        results = []
        query_lower = query.lower()

        # Search planet rules
        for planet, houses in self.planet_rules.items():
            for house, rules in houses.items():
                for rule in rules:
                    if query_lower in rule['result'].lower():
                        results.append({
                            'type': 'planet_rule',
                            'planet': planet,
                            'house': house,
                            **rule
                        })

        # Search house rules
        for house, rules in self.house_rules.items():
            for rule in rules:
                if query_lower in rule['signification'].lower():
                    results.append({
                        'type': 'house_signification',
                        'house': house,
                        **rule
                    })

        return results[:limit]

    def get_stats(self) -> Dict:
        """Get statistics about the loaded knowledge."""
        planet_rule_count = sum(
            len(rules) for houses in self.planet_rules.values()
            for rules in houses.values()
        )
        house_rule_count = sum(len(rules) for rules in self.house_rules.values())

        # Count divisional rules
        divisional_count = 0
        if hasattr(self, 'divisional_rules'):
            divisional_count = sum(len(rules) for rules in self.divisional_rules.values())

        # Count dasha timing rules
        dasha_timing_count = len(getattr(self, 'dasha_timing_rules', []))

        # Count aspect rules
        aspect_count = len(getattr(self, 'aspect_rules', []))

        # Count house lord rules
        house_lord_count = len(getattr(self, 'house_lord_rules', []))

        return {
            'planet_rules': planet_rule_count,
            'house_significations': house_rule_count,
            'yogas': len(self.yoga_rules),
            'timing_rules': len(self.timing_rules),
            'planets_with_dasha_info': len(self.dasha_rules),
            'divisional_rules': divisional_count,
            'dasha_timing_rules': dasha_timing_count,
            'aspect_rules': aspect_count,
            'house_lord_rules': house_lord_count
        }


# =============================================================================
# ENRICHED REASONING
# =============================================================================

def enrich_reasoning_with_knowledge(
    chart_digest: Dict,
    topic: str,
    base_reasoning: Dict
) -> Dict:
    """
    Enhance base reasoning with extracted knowledge.

    Takes the output from astro_reasoning_engine and adds:
    1. Specific planet-in-house effects from PVR texts
    2. Detailed house significations
    3. Applicable yoga effects
    """
    kb = ExtractedKnowledgeBase()

    enrichments = []
    planets = chart_digest.get('planets', {})
    topic_houses = _get_topic_houses(topic)

    # 1. Find planet-in-house effects for relevant planets
    for planet_name, planet_data in planets.items():
        if planet_name == 'Lagna':
            continue

        house = planet_data.get('house')
        if house and house in topic_houses:
            effects = kb.get_planet_house_effects(planet_name, house)
            for effect in effects[:2]:  # Limit to top 2 per planet
                enrichments.append({
                    'type': 'planet_effect',
                    'source': 'extracted_rules',
                    'planet': planet_name,
                    'house': house,
                    'effect': effect['result'],
                    'confidence': effect.get('confidence', 0.7),
                    'classical_source': effect.get('source', '')
                })

    # 2. Add house significations for topic houses
    for house in topic_houses[:2]:  # Primary houses only
        significations = kb.get_house_significations(house)
        if significations:
            enrichments.append({
                'type': 'house_signification',
                'source': 'extracted_rules',
                'house': house,
                'significations': significations[:3]  # Top 3
            })

    # 3. Check for applicable yogas
    yogas_in_chart = chart_digest.get('yogas', [])
    for yoga in yogas_in_chart:
        yoga_name = yoga.get('name', '')
        yoga_info = kb.get_yoga_info(yoga_name)
        if yoga_info:
            enrichments.append({
                'type': 'yoga_detail',
                'source': 'extracted_rules',
                'yoga': yoga_name,
                'effect': yoga_info.get('effect', ''),
                'classical_source': yoga_info.get('source', '')
            })

    # 4. Add dasha-specific effects
    dasha = chart_digest.get('active_dasha', {})
    for level in ['maha_dasha', 'antar_dasha', 'pratyantardasha']:
        planet = dasha.get(level)
        if planet:
            dasha_info = kb.get_dasha_effects(planet)
            if dasha_info.get('karakas'):
                enrichments.append({
                    'type': 'dasha_karaka',
                    'source': 'knowledge_graph',
                    'planet': planet,
                    'level': level,
                    'karakas': dasha_info['karakas']
                })

    # Merge enrichments into base reasoning
    enriched = base_reasoning.copy()
    enriched['knowledge_enrichments'] = enrichments
    enriched['knowledge_stats'] = kb.get_stats()

    # Build enriched narrative
    if enrichments:
        enriched_narrative = _build_enriched_narrative(
            base_reasoning.get('narrative', ''),
            enrichments,
            topic
        )
        enriched['narrative'] = enriched_narrative

    return enriched


def _get_topic_houses(topic: str) -> List[int]:
    """Get relevant houses for a topic."""
    topic_houses = {
        "career": [10, 6, 2, 11],
        "marriage": [7, 2, 11, 5],
        "wealth": [2, 11, 5, 9],
        "children": [5, 9, 2],
        "health": [1, 6, 8],
        "education": [4, 5, 9],
        "travel": [9, 12, 3, 7],
        "property": [4, 2, 11],
    }
    return topic_houses.get(topic.lower(), [1, 10])


def _build_enriched_narrative(
    base_narrative: str,
    enrichments: List[Dict],
    topic: str
) -> str:
    """Build narrative with enrichments from extracted knowledge."""

    narrative = base_narrative

    # Add planet effects
    planet_effects = [e for e in enrichments if e['type'] == 'planet_effect']
    if planet_effects:
        narrative += "\n\nFROM CLASSICAL TEXTS:\n"
        for eff in planet_effects[:3]:
            narrative += f"  - {eff['planet']} in {eff['house']}th: {eff['effect'][:100]}\n"

    # Add yoga details
    yoga_details = [e for e in enrichments if e['type'] == 'yoga_detail']
    if yoga_details:
        narrative += "\nYOGA EFFECTS:\n"
        for yoga in yoga_details[:2]:
            narrative += f"  - {yoga['yoga']}: {yoga['effect'][:80]}\n"

    return narrative


# =============================================================================
# CONVENIENCE FUNCTION
# =============================================================================

def get_enriched_reasoning(chart_digest: Dict, topic: str, question: str = "") -> Dict:
    """
    Get astrological reasoning enriched with extracted knowledge.

    This is the main entry point - combines base reasoning with 16k+ extracted rules.
    """
    # First, get base reasoning
    from backend.astro_reasoning_engine import get_astrological_reasoning
    base_reasoning = get_astrological_reasoning(chart_digest, topic, question)

    # Then enrich with extracted knowledge
    enriched = enrich_reasoning_with_knowledge(chart_digest, topic, base_reasoning)

    return enriched


# =============================================================================
# TEST / STATS
# =============================================================================

def print_knowledge_stats():
    """Print statistics about loaded knowledge."""
    kb = ExtractedKnowledgeBase()
    stats = kb.get_stats()

    print("=" * 50)
    print("EXTRACTED KNOWLEDGE BASE STATISTICS")
    print("=" * 50)
    for key, value in stats.items():
        print(f"  {key}: {value}")
    print()

    # Sample some rules
    print("SAMPLE PLANET RULES:")
    for planet in ['Saturn', 'Jupiter', 'Venus'][:2]:
        if planet in kb.planet_rules:
            for house in list(kb.planet_rules[planet].keys())[:2]:
                rules = kb.planet_rules[planet][house]
                if rules:
                    print(f"  {planet} in {house}th: {rules[0]['result'][:80]}")
    print()


if __name__ == "__main__":
    print_knowledge_stats()
