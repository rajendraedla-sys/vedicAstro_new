"""
Rule Mining Engine - LLM-based Astrological Rule Extraction
============================================================
Uses language models to extract deep astrological rules, correlations,
and patterns that simple regex patterns might miss.

Features:
- LLM-powered rule extraction
- Cross-reference validation
- Confidence scoring
- Pattern deduplication
- Rule categorization
"""

import json
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field, asdict
from pathlib import Path
import hashlib
import logging

logger = logging.getLogger(__name__)

# Try to import OpenAI
try:
    from openai_client import get_openai_client, call_openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


@dataclass
class MinedRule:
    """A rule extracted via LLM analysis."""
    rule_id: str
    rule_text: str
    rule_type: str  # yoga, timing, house, planet, aspect, nadi, lal_kitab, jaimini, kp
    category: str  # predictive, descriptive, remedial, timing

    # Astrological components
    planets: List[str] = field(default_factory=list)
    houses: List[int] = field(default_factory=list)
    signs: List[str] = field(default_factory=list)
    nakshatras: List[str] = field(default_factory=list)
    aspects: List[str] = field(default_factory=list)

    # Conditions and results
    condition: str = ""
    result: str = ""
    timing: str = ""  # When the result manifests

    # Metadata
    source_document: str = ""
    source_page: int = 0
    source_system: str = ""  # BPHS, Nadi, Lal Kitab, etc.
    confidence: float = 0.0

    # Cross-references
    similar_rules: List[str] = field(default_factory=list)
    contradicting_rules: List[str] = field(default_factory=list)
    supporting_texts: List[str] = field(default_factory=list)

    # Raw data
    raw_text: str = ""
    embedding: List[float] = field(default_factory=list)


RULE_EXTRACTION_PROMPT = """You are an expert Vedic astrologer analyzing classical texts. Extract ALL astrological rules from the following text.

For each rule found, identify:
1. The CONDITION (planetary positions, aspects, house placements)
2. The RESULT (what happens when condition is met)
3. The TIMING (when the result manifests - dasha, transit, age)
4. The CATEGORY (yoga, timing, house_signification, planet_behavior, aspect_effect, remedial)

Text to analyze:
---
{text}
---

Source: {source}
Page: {page}

Extract rules in this JSON format:
{{
    "rules": [
        {{
            "condition": "precise astrological condition",
            "result": "predicted outcome",
            "timing": "when it manifests (if mentioned)",
            "category": "rule category",
            "planets": ["list", "of", "planets"],
            "houses": [1, 2, 3],
            "signs": ["list", "of", "signs"],
            "aspects": ["conjunction", "trine", etc.],
            "confidence": 0.8,
            "classical_reference": "original Sanskrit/text reference if any"
        }}
    ],
    "key_concepts": ["list of important astrological concepts mentioned"],
    "cross_references": ["other texts or systems referenced"]
}}

Be thorough - extract EVERY rule, even subtle ones. Include:
- Explicit rules stated directly
- Implicit rules that can be derived
- Conditional modifications (e.g., "if aspected by Jupiter, result is enhanced")
- Timing correlations with dashas/transits
- House lord behaviors
- Nakshatra-based rules
- Any Nadi or Lal Kitab specific principles"""


PATTERN_DISCOVERY_PROMPT = """Analyze these extracted astrological rules and discover hidden patterns, correlations, and principles that may not be explicitly stated.

Rules to analyze:
{rules_json}

Look for:
1. COMMON PATTERNS: Rules that appear across multiple sources with slight variations
2. HIDDEN CORRELATIONS: Connections between different rules that suggest deeper principles
3. CONTRADICTIONS: Rules that contradict each other (note the sources)
4. SYNTHESIS: New rules that can be derived by combining existing rules
5. MISSING LINKS: Gaps in the rule set that suggest unstated principles

Output format:
{{
    "discovered_patterns": [
        {{
            "pattern_name": "descriptive name",
            "description": "what the pattern represents",
            "supporting_rules": ["rule_ids that support this"],
            "confidence": 0.85,
            "novel": true/false,
            "implications": ["what this pattern implies for predictions"]
        }}
    ],
    "correlations": [
        {{
            "rule_a": "rule_id",
            "rule_b": "rule_id",
            "relationship": "supporting/contradicting/modifying",
            "combined_insight": "what combining these rules tells us"
        }}
    ],
    "contradictions": [
        {{
            "rule_a": "rule_id",
            "rule_b": "rule_id",
            "resolution": "how to resolve or understand this contradiction"
        }}
    ],
    "derived_rules": [
        {{
            "derived_from": ["rule_ids"],
            "new_rule": "the synthesized rule",
            "reasoning": "how it was derived"
        }}
    ]
}}"""


class RuleMiningEngine:
    """LLM-powered rule extraction and pattern discovery."""

    def __init__(self, output_dir: str = None):
        self.output_dir = Path(output_dir) if output_dir else Path("extracted_knowledge")
        self.output_dir.mkdir(exist_ok=True)

        self.mined_rules: List[MinedRule] = []
        self.patterns: List[Dict] = []
        self.correlations: List[Dict] = []

        self.stats = {
            "chunks_processed": 0,
            "rules_extracted": 0,
            "patterns_discovered": 0,
            "llm_calls": 0
        }

    def extract_rules_from_chunk(self, text: str, source: str, page: int) -> List[MinedRule]:
        """Use LLM to extract rules from a text chunk."""
        if not OPENAI_AVAILABLE:
            logger.warning("OpenAI not available, using pattern-based extraction")
            return self._pattern_based_extraction(text, source, page)

        prompt = RULE_EXTRACTION_PROMPT.format(
            text=text[:4000],  # Limit text length
            source=source,
            page=page
        )

        try:
            response = call_openai(
                prompt,
                system="You are an expert Vedic astrologer and text analyst.",
                temperature=0.3,
                max_tokens=2000
            )

            self.stats["llm_calls"] += 1

            # Parse response
            result = self._parse_llm_response(response)

            if result and "rules" in result:
                rules = []
                for rule_data in result["rules"]:
                    rule = MinedRule(
                        rule_id=self._generate_rule_id(rule_data),
                        rule_text=f"{rule_data.get('condition', '')} -> {rule_data.get('result', '')}",
                        rule_type=self._classify_rule_type(rule_data),
                        category=rule_data.get("category", "general"),
                        planets=rule_data.get("planets", []),
                        houses=rule_data.get("houses", []),
                        signs=rule_data.get("signs", []),
                        aspects=rule_data.get("aspects", []),
                        condition=rule_data.get("condition", ""),
                        result=rule_data.get("result", ""),
                        timing=rule_data.get("timing", ""),
                        source_document=source,
                        source_page=page,
                        confidence=rule_data.get("confidence", 0.7),
                        raw_text=text[:500]
                    )
                    rules.append(rule)

                return rules

        except Exception as e:
            logger.error(f"LLM extraction failed: {e}")
            return self._pattern_based_extraction(text, source, page)

        return []

    def _pattern_based_extraction(self, text: str, source: str, page: int) -> List[MinedRule]:
        """Fallback pattern-based rule extraction."""
        rules = []

        # Yoga patterns
        yoga_patterns = [
            (r"(\w+)\s+yoga\s*[:\-]?\s*(.+?)(?:\.|$)", "yoga"),
            (r"when\s+(\w+)\s+is\s+(?:in|placed)\s+(\d+)(?:st|nd|rd|th)?\s+house\s*,?\s*(.+?)(?:\.|$)", "placement"),
            (r"lord\s+of\s+(\d+)(?:st|nd|rd|th)?\s+in\s+(\d+)(?:st|nd|rd|th)?\s*,?\s*(.+?)(?:\.|$)", "lord_placement"),
        ]

        for pattern, rule_type in yoga_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                rule = MinedRule(
                    rule_id=f"pattern_{hash(match.group(0))%100000}",
                    rule_text=match.group(0),
                    rule_type=rule_type,
                    category="predictive",
                    condition=match.group(1) if match.lastindex >= 1 else "",
                    result=match.group(match.lastindex) if match.lastindex else "",
                    source_document=source,
                    source_page=page,
                    confidence=0.6,
                    raw_text=match.group(0)
                )
                rules.append(rule)

        return rules

    def _parse_llm_response(self, response: str) -> Optional[Dict]:
        """Parse LLM response, handling potential JSON issues."""
        # Try direct JSON parse
        try:
            return json.loads(response)
        except:
            pass

        # Try to extract JSON from markdown code blocks
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', response)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except:
                pass

        # Try to find JSON object
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except:
                pass

        return None

    def _generate_rule_id(self, rule_data: Dict) -> str:
        """Generate unique ID for a rule."""
        content = f"{rule_data.get('condition', '')}{rule_data.get('result', '')}"
        return f"rule_{hashlib.md5(content.encode()).hexdigest()[:10]}"

    def _classify_rule_type(self, rule_data: Dict) -> str:
        """Classify the type of rule."""
        condition = rule_data.get("condition", "").lower()

        if "yoga" in condition:
            return "yoga"
        if "dasha" in condition or "period" in condition:
            return "timing"
        if "house" in condition or "bhava" in condition:
            return "house"
        if any(p.lower() in condition for p in ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]):
            return "planet"
        if "aspect" in condition or "drishti" in condition:
            return "aspect"

        return "general"

    def discover_patterns(self, rules: List[MinedRule], batch_size: int = 50) -> List[Dict]:
        """Discover patterns across extracted rules using LLM."""
        if not OPENAI_AVAILABLE or len(rules) < 10:
            return self._statistical_pattern_discovery(rules)

        patterns = []

        # Process rules in batches
        for i in range(0, len(rules), batch_size):
            batch = rules[i:i+batch_size]

            rules_json = json.dumps([{
                "rule_id": r.rule_id,
                "condition": r.condition,
                "result": r.result,
                "planets": r.planets,
                "houses": r.houses,
                "source": r.source_document
            } for r in batch], indent=2)

            prompt = PATTERN_DISCOVERY_PROMPT.format(rules_json=rules_json)

            try:
                response = call_openai(
                    prompt,
                    system="You are an expert pattern analyst for Vedic astrology rules.",
                    temperature=0.4,
                    max_tokens=2000
                )

                self.stats["llm_calls"] += 1
                result = self._parse_llm_response(response)

                if result:
                    if "discovered_patterns" in result:
                        patterns.extend(result["discovered_patterns"])
                    if "correlations" in result:
                        self.correlations.extend(result["correlations"])

            except Exception as e:
                logger.error(f"Pattern discovery failed: {e}")

        return patterns

    def _statistical_pattern_discovery(self, rules: List[MinedRule]) -> List[Dict]:
        """Statistical pattern discovery without LLM."""
        patterns = []

        # Count planet co-occurrences
        planet_pairs = {}
        for rule in rules:
            planets = rule.planets
            for i, p1 in enumerate(planets):
                for p2 in planets[i+1:]:
                    pair = tuple(sorted([p1, p2]))
                    if pair not in planet_pairs:
                        planet_pairs[pair] = {"count": 0, "rules": []}
                    planet_pairs[pair]["count"] += 1
                    planet_pairs[pair]["rules"].append(rule.rule_id)

        # Find frequent pairs
        for pair, data in planet_pairs.items():
            if data["count"] >= 3:
                patterns.append({
                    "pattern_name": f"{pair[0]}-{pair[1]} Combination Pattern",
                    "description": f"Frequent co-occurrence of {pair[0]} and {pair[1]} in rules",
                    "supporting_rules": data["rules"][:10],
                    "confidence": min(data["count"] / 10, 1.0),
                    "novel": False
                })

        # Count house frequency
        house_freq = {}
        for rule in rules:
            for house in rule.houses:
                if house not in house_freq:
                    house_freq[house] = {"count": 0, "rules": []}
                house_freq[house]["count"] += 1
                house_freq[house]["rules"].append(rule.rule_id)

        # Identify key houses
        for house, data in sorted(house_freq.items(), key=lambda x: -x[1]["count"])[:5]:
            patterns.append({
                "pattern_name": f"House {house} Significance Pattern",
                "description": f"House {house} appears frequently in rules ({data['count']} occurrences)",
                "supporting_rules": data["rules"][:10],
                "confidence": min(data["count"] / 20, 1.0),
                "novel": False
            })

        return patterns

    def process_chunks(self, chunks: List[Dict], limit: int = None):
        """Process text chunks to extract rules."""
        if limit:
            chunks = chunks[:limit]

        for i, chunk in enumerate(chunks):
            if i % 100 == 0:
                logger.info(f"Processing chunk {i+1}/{len(chunks)}")

            text = chunk.get("text", "")
            source = chunk.get("metadata", {}).get("source", "unknown")
            page = chunk.get("page_num", 0)

            if len(text) < 100:
                continue

            rules = self.extract_rules_from_chunk(text, source, page)
            self.mined_rules.extend(rules)

            self.stats["chunks_processed"] += 1
            self.stats["rules_extracted"] += len(rules)

        # Discover patterns
        if len(self.mined_rules) >= 10:
            self.patterns = self.discover_patterns(self.mined_rules)
            self.stats["patterns_discovered"] = len(self.patterns)

    def deduplicate_rules(self):
        """Remove duplicate rules based on content similarity."""
        seen = {}
        unique_rules = []

        for rule in self.mined_rules:
            key = f"{rule.condition}|{rule.result}"
            key = re.sub(r'\s+', ' ', key.lower())

            if key not in seen:
                seen[key] = rule
                unique_rules.append(rule)
            else:
                # Merge sources
                existing = seen[key]
                existing.supporting_texts.append(rule.source_document)
                existing.confidence = min(existing.confidence + 0.1, 1.0)

        self.mined_rules = unique_rules
        logger.info(f"Deduplicated to {len(unique_rules)} unique rules")

    def save_results(self):
        """Save all mined rules and patterns."""
        # Save rules
        rules_file = self.output_dir / "mined_rules.json"
        with open(rules_file, "w", encoding="utf-8") as f:
            json.dump([asdict(r) for r in self.mined_rules], f, indent=2, ensure_ascii=False)

        # Save patterns
        patterns_file = self.output_dir / "discovered_patterns.json"
        with open(patterns_file, "w", encoding="utf-8") as f:
            json.dump({
                "patterns": self.patterns,
                "correlations": self.correlations
            }, f, indent=2, ensure_ascii=False)

        # Save stats
        stats_file = self.output_dir / "mining_stats.json"
        with open(stats_file, "w", encoding="utf-8") as f:
            json.dump(self.stats, f, indent=2)

        logger.info(f"Saved {len(self.mined_rules)} rules and {len(self.patterns)} patterns")

        return {
            "rules_file": str(rules_file),
            "patterns_file": str(patterns_file),
            "stats": self.stats
        }


def mine_rules_from_chunks(chunks_file: str, output_dir: str = None, use_llm: bool = True, limit: int = None) -> Dict:
    """Main entry point for rule mining."""
    # Load chunks
    with open(chunks_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    logger.info(f"Loaded {len(chunks)} chunks for rule mining")

    engine = RuleMiningEngine(output_dir)
    engine.process_chunks(chunks, limit=limit)
    engine.deduplicate_rules()

    return engine.save_results()


if __name__ == "__main__":
    result = mine_rules_from_chunks(
        "D:\\vedicastro\\backend\\extracted_knowledge\\all_chunks.json",
        "D:\\vedicastro\\backend\\extracted_knowledge"
    )
    print(f"Mining complete: {result}")
