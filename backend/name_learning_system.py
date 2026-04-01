"""
Name-Chart Learning System
==========================

Records observations about name-chart correlations and learns over time.

Key Features:
1. Record when classical syllable-nakshatra mapping MATCHES actual observation
2. Record when classical mapping DIFFERS from observation (like "Praveen" -> Tula)
3. Build alternative mappings based on accumulated observations
4. Weight classical vs observed correlations

The system learns:
- Which signifier type (house lord, karaka, aspect) most often matches
- When classical syllable mapping is wrong
- Alternative phonetic interpretations that work better

Example:
    "Praveen" classically maps to Virgo (Pa = Uttara Phalguni pada 3)
    But if we observe "Praveen" often appears when:
    - 4th lord is in Libra
    - Venus is in Swati nakshatra
    - 7th house has Libra planets
    Then we learn that "Praveen" might correlate to Libra through other mechanisms.
"""

import json
import logging
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from collections import defaultdict

logger = logging.getLogger(__name__)


# =============================================================================
# OBSERVATION DATA CLASSES
# =============================================================================

@dataclass
class NameObservation:
    """A single observation of a name-chart correlation."""
    # Name details
    name: str
    extracted_syllable: str
    classical_nakshatra: str
    classical_rashi: str

    # Chart context
    chart_id: str
    relation: str  # native, father, mother, spouse, child

    # What was ACTUALLY found in chart
    observed_correlations: List[Dict]  # List of {type, planet, nakshatra, rashi}

    # User feedback
    user_confirmed_match: Optional[bool] = None  # Did user say correlation is accurate?
    user_indicated_rashi: Optional[str] = None  # If user says "this name is actually Tula"

    # Metadata
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    confidence_at_observation: float = 0.5


@dataclass
class LearnedCorrelation:
    """A correlation learned from observations."""
    syllable: str
    classical_mapping: str  # Classical nakshatra/rashi
    observed_mapping: str   # What we observed
    match_count: int = 0
    mismatch_count: int = 0
    confidence: float = 0.5
    signifier_types_that_work: List[str] = field(default_factory=list)


# =============================================================================
# LEARNING DATABASE
# =============================================================================

class NameLearningDatabase:
    """
    Stores and retrieves name correlation observations.

    File structure:
    - observations.json: Raw observations
    - learned_mappings.json: Aggregated learnings
    - signifier_weights.json: Which signifier types work best per relation
    """

    def __init__(self, base_path: str = "backend/learning/name_correlations"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

        self.observations_file = self.base_path / "observations.json"
        self.mappings_file = self.base_path / "learned_mappings.json"
        self.weights_file = self.base_path / "signifier_weights.json"

        self.observations: List[NameObservation] = []
        self.learned_mappings: Dict[str, LearnedCorrelation] = {}
        self.signifier_weights: Dict[str, Dict[str, float]] = {}

        self._load_all()

    def _load_all(self):
        """Load all data from files."""
        # Load observations
        if self.observations_file.exists():
            try:
                with open(self.observations_file, 'r') as f:
                    data = json.load(f)
                    self.observations = [NameObservation(**obs) for obs in data]
            except Exception as e:
                logger.warning(f"Could not load observations: {e}")

        # Load learned mappings
        if self.mappings_file.exists():
            try:
                with open(self.mappings_file, 'r') as f:
                    data = json.load(f)
                    self.learned_mappings = {
                        k: LearnedCorrelation(**v) for k, v in data.items()
                    }
            except Exception as e:
                logger.warning(f"Could not load mappings: {e}")

        # Load signifier weights
        if self.weights_file.exists():
            try:
                with open(self.weights_file, 'r') as f:
                    self.signifier_weights = json.load(f)
            except Exception as e:
                logger.warning(f"Could not load weights: {e}")

    def _save_all(self):
        """Save all data to files."""
        try:
            with open(self.observations_file, 'w') as f:
                json.dump([asdict(obs) for obs in self.observations], f, indent=2)

            with open(self.mappings_file, 'w') as f:
                json.dump({k: asdict(v) for k, v in self.learned_mappings.items()}, f, indent=2)

            with open(self.weights_file, 'w') as f:
                json.dump(self.signifier_weights, f, indent=2)
        except Exception as e:
            logger.error(f"Could not save learning data: {e}")

    def record_observation(self, observation: NameObservation):
        """Record a new observation."""
        self.observations.append(observation)
        self._update_learned_mappings(observation)
        self._update_signifier_weights(observation)
        self._save_all()

    def _update_learned_mappings(self, obs: NameObservation):
        """Update learned mappings based on new observation."""
        key = obs.extracted_syllable.lower()

        if key not in self.learned_mappings:
            self.learned_mappings[key] = LearnedCorrelation(
                syllable=key,
                classical_mapping=obs.classical_rashi,
                observed_mapping=obs.classical_rashi,
                match_count=0,
                mismatch_count=0
            )

        mapping = self.learned_mappings[key]

        # Check if observation matches classical mapping
        if obs.user_confirmed_match:
            mapping.match_count += 1
        elif obs.user_indicated_rashi and obs.user_indicated_rashi != obs.classical_rashi:
            mapping.mismatch_count += 1
            # Track the alternative
            if mapping.observed_mapping == mapping.classical_mapping:
                mapping.observed_mapping = obs.user_indicated_rashi
            elif obs.user_indicated_rashi == mapping.observed_mapping:
                pass  # Confirms the learned alternative

        # Update confidence
        total = mapping.match_count + mapping.mismatch_count
        if total > 0:
            mapping.confidence = mapping.match_count / total

        # Track which signifier types work
        for corr in obs.observed_correlations:
            sig_type = corr.get("type", "")
            if sig_type and sig_type not in mapping.signifier_types_that_work:
                mapping.signifier_types_that_work.append(sig_type)

    def _update_signifier_weights(self, obs: NameObservation):
        """Update weights for signifier types based on observation."""
        relation = obs.relation

        if relation not in self.signifier_weights:
            self.signifier_weights[relation] = {}

        for corr in obs.observed_correlations:
            sig_type = corr.get("type", "")
            if not sig_type:
                continue

            if sig_type not in self.signifier_weights[relation]:
                self.signifier_weights[relation][sig_type] = {
                    "total": 0,
                    "matches": 0,
                    "weight": 0.5
                }

            self.signifier_weights[relation][sig_type]["total"] += 1
            if obs.user_confirmed_match:
                self.signifier_weights[relation][sig_type]["matches"] += 1

            # Recalculate weight
            total = self.signifier_weights[relation][sig_type]["total"]
            matches = self.signifier_weights[relation][sig_type]["matches"]
            self.signifier_weights[relation][sig_type]["weight"] = matches / total if total > 0 else 0.5

    def get_best_signifier_types(self, relation: str) -> List[Tuple[str, float]]:
        """Get signifier types ranked by effectiveness for a relation."""
        if relation not in self.signifier_weights:
            # Return default weights
            return [
                ("house_lord_nakshatra", 0.90),
                ("karaka_nakshatra", 0.85),
                ("house_lord_sign", 0.75),
                ("planet_in_house", 0.70),
            ]

        weights = self.signifier_weights[relation]
        ranked = [(k, v["weight"]) for k, v in weights.items()]
        ranked.sort(key=lambda x: x[1], reverse=True)
        return ranked

    def get_alternative_mapping(self, syllable: str) -> Optional[str]:
        """
        Get alternative rashi mapping if classical doesn't work well.

        Returns the observed mapping if mismatch_count > match_count
        """
        key = syllable.lower()
        if key not in self.learned_mappings:
            return None

        mapping = self.learned_mappings[key]
        if mapping.mismatch_count > mapping.match_count:
            return mapping.observed_mapping
        return None


# =============================================================================
# PHONETIC LEARNING
# =============================================================================

class PhoneticLearner:
    """
    Learns alternative phonetic interpretations of names.

    Example: If "Praveen" consistently correlates with Libra charts,
    we might learn that the "Pr" combination has Libra energy
    even though "Pa" classically maps to Virgo.
    """

    def __init__(self, db: NameLearningDatabase):
        self.db = db

    def suggest_alternative_syllable(self, name: str) -> Optional[str]:
        """
        Suggest alternative syllable interpretation based on learnings.

        For "Praveen":
        - Classical: "Pa" -> Virgo
        - If we've learned "Pr" -> Libra, suggest that
        """
        name = name.lower()

        # Check various syllable interpretations
        potential_syllables = []

        # First 2 chars
        if len(name) >= 2:
            potential_syllables.append(name[:2])
        # First char + next vowel
        if len(name) >= 1:
            potential_syllables.append(name[0])

        for syl in potential_syllables:
            alt = self.db.get_alternative_mapping(syl)
            if alt:
                return alt

        return None

    def analyze_name_patterns(self) -> Dict[str, Dict]:
        """
        Analyze patterns in name observations.

        Returns patterns like:
        - Names starting with 'Pr' often correlate to X
        - Names with 'een' ending often correlate to Y
        """
        patterns = defaultdict(lambda: defaultdict(int))

        for obs in self.db.observations:
            name = obs.name.lower()

            # Track starting patterns
            for length in [1, 2, 3]:
                if len(name) >= length:
                    prefix = name[:length]
                    rashi = obs.user_indicated_rashi or obs.classical_rashi
                    patterns[f"prefix_{length}"][f"{prefix}:{rashi}"] += 1

        return dict(patterns)


# =============================================================================
# INTEGRATED LEARNING ANALYZER
# =============================================================================

class LearningNameAnalyzer:
    """
    Combines classical analysis with learned patterns.

    This is the main class to use for name analysis that improves over time.
    """

    def __init__(self, chart_data: Dict, learning_db: Optional[NameLearningDatabase] = None):
        from backend.deep_name_analysis import DeepNameAnalyzer

        self.chart_data = chart_data
        self.classical_analyzer = DeepNameAnalyzer(chart_data)
        self.db = learning_db or NameLearningDatabase()
        self.phonetic_learner = PhoneticLearner(self.db)

    def analyze_with_learning(self, name: str, relation: str) -> Dict:
        """
        Analyze a name using both classical rules and learned patterns.

        Returns analysis with:
        - Classical interpretation
        - Learned adjustments
        - Confidence levels
        - Suggestions for validation
        """
        # Get classical analysis
        classical = self.classical_analyzer.analyze_name(name, relation)

        # Check for learned alternatives
        alternative_rashi = self.phonetic_learner.suggest_alternative_syllable(name)

        # Get best signifier types from learning
        best_signifiers = self.db.get_best_signifier_types(relation)

        # Build combined result
        result = {
            "name": name,
            "relation": relation,
            "syllable_extracted": classical.extracted_syllable,

            "classical_analysis": {
                "nakshatras": classical.possible_nakshatras,
                "rashis": classical.possible_rashis,
                "score": classical.total_score,
                "matches": [
                    {
                        "type": m.signifier_type,
                        "planet": m.planet,
                        "nakshatra": m.nakshatra,
                        "score": m.match_score
                    }
                    for m in classical.matches
                ],
                "interpretation": classical.interpretation
            },

            "learned_adjustments": {
                "alternative_rashi": alternative_rashi,
                "best_signifier_types": best_signifiers[:5],
                "has_learned_data": len(self.db.observations) > 0
            },

            "combined_interpretation": self._generate_combined_interpretation(
                name, relation, classical, alternative_rashi
            ),

            "validation_prompt": self._generate_validation_prompt(
                name, relation, classical, alternative_rashi
            )
        }

        return result

    def _generate_combined_interpretation(
        self,
        name: str,
        relation: str,
        classical,
        alternative_rashi: Optional[str]
    ) -> str:
        """Generate interpretation combining classical + learned."""
        parts = []

        # Classical interpretation
        parts.append(classical.interpretation)

        # Add learned alternative if exists
        if alternative_rashi:
            parts.append(
                f"\nBased on observed patterns, '{name}' may also correlate with "
                f"{alternative_rashi}. This differs from classical mapping."
            )

        # Add learning status
        if len(self.db.observations) >= 10:
            parts.append(
                f"\n[Learning system has {len(self.db.observations)} observations]"
            )

        return " ".join(parts)

    def _generate_validation_prompt(
        self,
        name: str,
        relation: str,
        classical,
        alternative_rashi: Optional[str]
    ) -> Dict:
        """Generate a prompt to ask user for validation."""
        return {
            "question": f"Does '{name}' feel connected to {relation}'s chart indicators?",
            "options": [
                {
                    "label": f"Yes, matches {classical.possible_rashis[0] if classical.possible_rashis else 'chart'}",
                    "action": "confirm_classical"
                },
                {
                    "label": f"No, it feels more like {alternative_rashi or 'different rashi'}",
                    "action": "indicate_alternative"
                },
                {
                    "label": "I know the actual rashi connection",
                    "action": "specify_rashi"
                }
            ],
            "purpose": "This feedback helps improve name analysis accuracy over time"
        }

    def _update_conjunct_learning(
        self,
        name: str,
        interpretation_type: str,
        was_correct: bool
    ):
        """
        Update learning data about which interpretation (dominant vs classical)
        works better for conjunct consonants.

        This helps the system learn:
        - For "Pra" names, is dominant (Ra) or classical (Pa) more accurate?
        - Which conjunct types favor which interpretation?
        """
        from backend.deep_name_analysis import get_all_name_interpretations

        interpretations = get_all_name_interpretations(name)
        if not interpretations.get("has_conjunct"):
            return  # No conjunct to learn from

        conjunct_type = interpretations.get("conjunct_type", "")
        if not conjunct_type:
            return

        # Store conjunct learning in signifier_weights under special key
        conjunct_key = f"conjunct:{conjunct_type}"
        if conjunct_key not in self.db.signifier_weights:
            self.db.signifier_weights[conjunct_key] = {
                "dominant_correct": 0,
                "classical_correct": 0,
                "total": 0,
                "preferred": "dominant"  # Default preference
            }

        self.db.signifier_weights[conjunct_key]["total"] += 1
        if was_correct:
            if interpretation_type == "dominant":
                self.db.signifier_weights[conjunct_key]["dominant_correct"] += 1
            else:
                self.db.signifier_weights[conjunct_key]["classical_correct"] += 1

        # Update preferred interpretation based on data
        dom = self.db.signifier_weights[conjunct_key]["dominant_correct"]
        cla = self.db.signifier_weights[conjunct_key]["classical_correct"]
        self.db.signifier_weights[conjunct_key]["preferred"] = "dominant" if dom >= cla else "classical"

    def get_preferred_interpretation(self, name: str) -> str:
        """
        Get the preferred interpretation type for a name based on learned data.

        Returns "dominant" or "classical" based on which has been more accurate
        for names with similar conjunct types.
        """
        from backend.deep_name_analysis import get_all_name_interpretations

        interpretations = get_all_name_interpretations(name)
        if not interpretations.get("has_conjunct"):
            return "dominant"  # Default for non-conjunct names

        conjunct_type = interpretations.get("conjunct_type", "")
        conjunct_key = f"conjunct:{conjunct_type}"

        if conjunct_key in self.db.signifier_weights:
            return self.db.signifier_weights[conjunct_key].get("preferred", "dominant")

        return "dominant"  # Default to dominant sound interpretation

    def record_user_feedback(
        self,
        name: str,
        relation: str,
        confirmed_match: bool,
        indicated_rashi: Optional[str] = None,
        interpretation_used: str = "dominant"  # "dominant" or "classical"
    ):
        """
        Record user feedback about a name analysis.

        Args:
            name: The name analyzed
            relation: Family relation (father, mother, etc.)
            confirmed_match: Whether user confirmed the analysis was accurate
            indicated_rashi: If user says "this name is actually X rashi"
            interpretation_used: Which interpretation was used - "dominant" (conjunct
                                 consonant dominant sound) or "classical" (first consonant)
        """
        from backend.deep_name_analysis import (
            get_syllable_from_name,
            get_nakshatras_for_name,
            get_rashis_for_name,
            get_all_name_interpretations
        )

        # Get both interpretations for learning
        interpretations = get_all_name_interpretations(name)

        # Use the interpretation that was validated by user
        if interpretation_used == "dominant":
            syllable = interpretations["dominant"]["syllable"]
            nakshatras = interpretations["dominant"]["nakshatras"]
            rashis = interpretations["dominant"]["rashis"]
        else:
            syllable = interpretations["classical"]["syllable"]
            nakshatras = interpretations["classical"]["nakshatras"]
            rashis = interpretations["classical"]["rashis"]

        # If user indicated a specific rashi, check which interpretation matches
        if indicated_rashi:
            if indicated_rashi in interpretations["dominant"]["rashis"]:
                # User confirmed dominant interpretation is correct
                self._update_conjunct_learning(name, "dominant", True)
            elif indicated_rashi in interpretations["classical"]["rashis"]:
                # User says classical interpretation is correct
                self._update_conjunct_learning(name, "classical", True)
            else:
                # Neither matches - record as mismatch for both
                self._update_conjunct_learning(name, interpretation_used, False)

        classical = self.classical_analyzer.analyze_name(name, relation)

        observation = NameObservation(
            name=name,
            extracted_syllable=syllable,
            classical_nakshatra=nakshatras[0] if nakshatras else "",
            classical_rashi=rashis[0] if rashis else "",
            chart_id=self.chart_data.get("id", "unknown"),
            relation=relation,
            observed_correlations=[
                {
                    "type": m.signifier_type,
                    "planet": m.planet,
                    "nakshatra": m.nakshatra,
                    "rashi": m.rashi
                }
                for m in classical.matches
            ],
            user_confirmed_match=confirmed_match,
            user_indicated_rashi=indicated_rashi
        )

        self.db.record_observation(observation)

        return {
            "recorded": True,
            "observation_count": len(self.db.observations),
            "message": "Thank you! This helps improve name analysis accuracy."
        }


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def analyze_name_with_learning(
    name: str,
    relation: str,
    chart_data: Dict
) -> Dict:
    """Quick function to analyze a name with learning system."""
    analyzer = LearningNameAnalyzer(chart_data)
    return analyzer.analyze_with_learning(name, relation)


def record_name_feedback(
    name: str,
    relation: str,
    chart_data: Dict,
    confirmed_match: bool,
    indicated_rashi: Optional[str] = None
) -> Dict:
    """Quick function to record name feedback."""
    analyzer = LearningNameAnalyzer(chart_data)
    return analyzer.record_user_feedback(name, relation, confirmed_match, indicated_rashi)


# =============================================================================
# MODULE EXPORTS
# =============================================================================

__all__ = [
    "NameObservation",
    "LearnedCorrelation",
    "NameLearningDatabase",
    "PhoneticLearner",
    "LearningNameAnalyzer",
    "analyze_name_with_learning",
    "record_name_feedback",
]
