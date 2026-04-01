"""
Dasha-Event Confidence Tiers System
====================================

Defines confidence tiers for astrological rules based on classical text support.

The system assigns confidence scores to rules based on:
1. Source authority (BPHS vs secondary texts)
2. Specificity of citation (shloka number vs general chapter)
3. Cross-validation across multiple texts
4. Empirical validation from modern practice

Tier System:
- Tier 1 (95%): Direct BPHS quote with shloka number
- Tier 2 (85%): Derived from BPHS principle
- Tier 3 (75%): Supported by Phaladeepika/Jataka Parijata
- Tier 4 (65%): Nadi tradition with modern validation
- Tier 5 (55%): Experience-based, needs validation
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# CONFIDENCE TIER DEFINITIONS
# =============================================================================

class ConfidenceTier(Enum):
    """Confidence tiers based on classical text support."""
    TIER_1_BPHS_DIRECT = "tier_1"      # 0.95 - Direct BPHS quote with shloka
    TIER_2_BPHS_DERIVED = "tier_2"     # 0.85 - Derived from BPHS principle
    TIER_3_SECONDARY_TEXT = "tier_3"   # 0.75 - Other classical texts
    TIER_4_NADI_VALIDATED = "tier_4"   # 0.65 - Nadi with validation
    TIER_5_EMPIRICAL = "tier_5"        # 0.55 - Experience-based


@dataclass
class ConfidenceTierConfig:
    """Configuration for a confidence tier."""
    tier: ConfidenceTier
    base_confidence: float
    description: str
    requirements: List[str]
    examples: List[str] = field(default_factory=list)


CONFIDENCE_TIERS: Dict[ConfidenceTier, ConfidenceTierConfig] = {
    ConfidenceTier.TIER_1_BPHS_DIRECT: ConfidenceTierConfig(
        tier=ConfidenceTier.TIER_1_BPHS_DIRECT,
        base_confidence=0.95,
        description="Direct BPHS quote with shloka number",
        requirements=[
            "Exact BPHS chapter and shloka citation",
            "Verbatim or near-verbatim quote",
            "Clear, unambiguous interpretation"
        ],
        examples=[
            "BPHS Ch.46, Sl.1-4: Venus dasha as 7th lord brings marriage",
            "BPHS Ch.24, Sl.15: Sun in 10th gives government authority"
        ]
    ),
    ConfidenceTier.TIER_2_BPHS_DERIVED: ConfidenceTierConfig(
        tier=ConfidenceTier.TIER_2_BPHS_DERIVED,
        base_confidence=0.85,
        description="Derived from BPHS principle with logical extension",
        requirements=[
            "BPHS chapter reference (may not have exact shloka)",
            "Logical derivation from stated principle",
            "No contradiction with other BPHS principles"
        ],
        examples=[
            "BPHS Ch.46: Saturn naturally delays marriage (derived from slow nature)",
            "BPHS Ch.24: Mercury gives intellectual professions (derived from karaka nature)"
        ]
    ),
    ConfidenceTier.TIER_3_SECONDARY_TEXT: ConfidenceTierConfig(
        tier=ConfidenceTier.TIER_3_SECONDARY_TEXT,
        base_confidence=0.75,
        description="Supported by Phaladeepika, Jataka Parijata, or Saravali",
        requirements=[
            "Citation from recognized classical text (not BPHS)",
            "No contradiction with BPHS",
            "Consistent with broader Jyotish principles"
        ],
        examples=[
            "Phala Deepika Ch.17: Rahu in 7th brings unconventional spouse",
            "Jataka Parijata: Jupiter-Moon connection gives emotional bond"
        ]
    ),
    ConfidenceTier.TIER_4_NADI_VALIDATED: ConfidenceTierConfig(
        tier=ConfidenceTier.TIER_4_NADI_VALIDATED,
        base_confidence=0.65,
        description="Nadi tradition with modern empirical validation",
        requirements=[
            "Source from Nadi literature or tradition",
            "Validated through case studies",
            "Consistent with Parashara principles"
        ],
        examples=[
            "Secrets of Nadi: Saturn-Venus-Mercury chain for wealth",
            "R.G. Rao Nadi: Specific planetary chain activations"
        ]
    ),
    ConfidenceTier.TIER_5_EMPIRICAL: ConfidenceTierConfig(
        tier=ConfidenceTier.TIER_5_EMPIRICAL,
        base_confidence=0.55,
        description="Experience-based rules needing validation",
        requirements=[
            "Based on practitioner observation",
            "Needs retrospective validation",
            "May be upgraded with more evidence"
        ],
        examples=[
            "Modern observation: Rahu in career houses gives IT/tech jobs",
            "Contemporary pattern: Saturn return brings career change"
        ]
    )
}


# =============================================================================
# CLASSICAL TEXT AUTHORITY RANKING
# =============================================================================

CLASSICAL_TEXT_AUTHORITY = {
    # Primary authority (BPHS-level)
    "BPHS": {"authority_level": 1.0, "full_name": "Brihat Parashara Hora Shastra"},
    "Brihat Parashara Hora Shastra": {"authority_level": 1.0, "full_name": "Brihat Parashara Hora Shastra"},

    # Secondary classical texts
    "Phala Deepika": {"authority_level": 0.85, "full_name": "Phala Deepika by Mantreswara"},
    "Phaladeepika": {"authority_level": 0.85, "full_name": "Phala Deepika by Mantreswara"},
    "Jataka Parijata": {"authority_level": 0.85, "full_name": "Jataka Parijata by Vaidyanatha Dikshita"},
    "Saravali": {"authority_level": 0.80, "full_name": "Saravali by Kalyan Varma"},
    "Brihat Jataka": {"authority_level": 0.80, "full_name": "Brihat Jataka by Varahamihira"},
    "Uttara Kalamrita": {"authority_level": 0.75, "full_name": "Uttara Kalamrita by Kalidasa"},

    # Jaimini texts
    "Jaimini Sutras": {"authority_level": 0.90, "full_name": "Jaimini Sutras (Upadesa Sutras)"},

    # Nadi texts
    "Secrets of Nadi Astrology": {"authority_level": 0.70, "full_name": "Secrets of Nadi Astrology"},
    "Nadi": {"authority_level": 0.70, "full_name": "Nadi Astrology texts"},

    # Modern authoritative works
    "PVR Lessons": {"authority_level": 0.75, "full_name": "PVR Narasimha Rao - Lessons on Vedic Astrology"},
    "K.N. Rao": {"authority_level": 0.75, "full_name": "K.N. Rao - Timing Events Through Vimshottari Dasha"},
}


# =============================================================================
# CONFIDENCE MODIFIERS
# =============================================================================

@dataclass
class ConfidenceModifier:
    """Factors that modify base confidence."""
    name: str
    modifier: float  # Additive modifier (-0.15 to +0.10)
    condition: str


CONFIDENCE_MODIFIERS: List[ConfidenceModifier] = [
    # Positive modifiers
    ConfidenceModifier(
        name="multiple_text_support",
        modifier=+0.05,
        condition="Rule supported by 2+ classical texts"
    ),
    ConfidenceModifier(
        name="exact_shloka_reference",
        modifier=+0.03,
        condition="Exact shloka number provided"
    ),
    ConfidenceModifier(
        name="empirically_validated",
        modifier=+0.05,
        condition="Rule validated through case studies"
    ),
    ConfidenceModifier(
        name="consistent_across_charts",
        modifier=+0.04,
        condition="Rule shows >80% accuracy in retrospective testing"
    ),

    # Negative modifiers
    ConfidenceModifier(
        name="interpretation_ambiguity",
        modifier=-0.05,
        condition="Multiple valid interpretations exist"
    ),
    ConfidenceModifier(
        name="missing_source_text",
        modifier=-0.10,
        condition="Classical source cannot be verified"
    ),
    ConfidenceModifier(
        name="modern_adaptation",
        modifier=-0.05,
        condition="Rule adapted for modern context"
    ),
    ConfidenceModifier(
        name="contradicts_other_text",
        modifier=-0.08,
        condition="Rule contradicts another classical source"
    ),
]


# =============================================================================
# CONFIDENCE CALCULATION
# =============================================================================

def determine_confidence_tier(
    classical_reference: str,
    has_shloka: bool = False,
    secondary_sources: int = 0,
    empirically_validated: bool = False
) -> Tuple[ConfidenceTier, float]:
    """
    Determine confidence tier and score based on source analysis.

    Args:
        classical_reference: The citation string
        has_shloka: Whether exact shloka number is provided
        secondary_sources: Number of additional supporting sources
        empirically_validated: Whether rule has been validated

    Returns:
        Tuple of (ConfidenceTier, adjusted_confidence)
    """
    reference_upper = classical_reference.upper()

    # Determine base tier
    if "BPHS" in reference_upper or "BRIHAT PARASHARA" in reference_upper:
        if has_shloka or "SL." in reference_upper or "SHLOKA" in reference_upper:
            tier = ConfidenceTier.TIER_1_BPHS_DIRECT
        else:
            tier = ConfidenceTier.TIER_2_BPHS_DERIVED
    elif any(text.upper() in reference_upper for text in
             ["PHALA DEEPIKA", "PHALADEEPIKA", "JATAKA PARIJATA",
              "SARAVALI", "BRIHAT JATAKA", "JAIMINI"]):
        tier = ConfidenceTier.TIER_3_SECONDARY_TEXT
    elif "NADI" in reference_upper:
        tier = ConfidenceTier.TIER_4_NADI_VALIDATED
    else:
        tier = ConfidenceTier.TIER_5_EMPIRICAL

    # Get base confidence
    base_confidence = CONFIDENCE_TIERS[tier].base_confidence

    # Apply modifiers
    if secondary_sources >= 2:
        base_confidence += 0.05
    if has_shloka and tier != ConfidenceTier.TIER_1_BPHS_DIRECT:
        base_confidence += 0.03
    if empirically_validated:
        base_confidence += 0.05

    # Cap at 0.98
    final_confidence = min(base_confidence, 0.98)

    return tier, round(final_confidence, 2)


def calculate_rule_confidence(
    rule: Dict,
    validation_results: Optional[Dict] = None
) -> Dict:
    """
    Calculate confidence for a rule based on its properties.

    Args:
        rule: Rule dictionary with classical_reference, confidence fields
        validation_results: Optional dict with validation accuracy

    Returns:
        Dict with tier, confidence, and breakdown
    """
    classical_ref = rule.get("classical_reference", "")
    base_confidence = rule.get("confidence", 0.5)

    # Check for shloka reference
    has_shloka = any(marker in classical_ref.upper()
                     for marker in ["SL.", "SHLOKA", "VERSE"])

    # Determine tier
    tier, calculated_confidence = determine_confidence_tier(
        classical_ref,
        has_shloka=has_shloka
    )

    # If validation results provided, adjust
    if validation_results:
        accuracy = validation_results.get("accuracy", 0)
        if accuracy >= 0.80:
            calculated_confidence = min(calculated_confidence + 0.05, 0.98)
        elif accuracy <= 0.40:
            calculated_confidence = max(calculated_confidence - 0.10, 0.30)

    # Use higher of calculated vs provided confidence if tier is high
    if tier in [ConfidenceTier.TIER_1_BPHS_DIRECT, ConfidenceTier.TIER_2_BPHS_DERIVED]:
        final_confidence = max(calculated_confidence, base_confidence)
    else:
        final_confidence = calculated_confidence

    return {
        "tier": tier.value,
        "tier_name": tier.name,
        "tier_description": CONFIDENCE_TIERS[tier].description,
        "base_confidence": base_confidence,
        "calculated_confidence": calculated_confidence,
        "final_confidence": final_confidence,
        "classical_reference": classical_ref,
        "has_shloka": has_shloka,
        "requirements_met": CONFIDENCE_TIERS[tier].requirements
    }


def get_tier_for_confidence(confidence: float) -> ConfidenceTier:
    """Get the appropriate tier for a given confidence value."""
    if confidence >= 0.90:
        return ConfidenceTier.TIER_1_BPHS_DIRECT
    elif confidence >= 0.80:
        return ConfidenceTier.TIER_2_BPHS_DERIVED
    elif confidence >= 0.70:
        return ConfidenceTier.TIER_3_SECONDARY_TEXT
    elif confidence >= 0.60:
        return ConfidenceTier.TIER_4_NADI_VALIDATED
    else:
        return ConfidenceTier.TIER_5_EMPIRICAL


def format_confidence_display(confidence: float, tier: ConfidenceTier) -> str:
    """Format confidence for display in reports."""
    tier_labels = {
        ConfidenceTier.TIER_1_BPHS_DIRECT: "BPHS Direct",
        ConfidenceTier.TIER_2_BPHS_DERIVED: "BPHS Derived",
        ConfidenceTier.TIER_3_SECONDARY_TEXT: "Classical",
        ConfidenceTier.TIER_4_NADI_VALIDATED: "Nadi",
        ConfidenceTier.TIER_5_EMPIRICAL: "Empirical"
    }

    percent = int(confidence * 100)
    label = tier_labels.get(tier, "Unknown")

    return f"{percent}% [{label}]"


# =============================================================================
# RULE VALIDATION FEEDBACK
# =============================================================================

@dataclass
class RuleValidationFeedback:
    """Feedback for updating rule confidence based on validation."""
    rule_id: str
    original_confidence: float
    validation_matches: int
    validation_total: int
    new_confidence: float
    tier_change: Optional[str] = None


def calculate_validation_adjustment(
    original_confidence: float,
    matches: int,
    total: int,
    decay_factor: float = 0.9
) -> float:
    """
    Calculate adjusted confidence based on validation results.

    Uses Bayesian-style update where:
    - High match rate increases confidence (but slowly)
    - Low match rate decreases confidence (more quickly)

    Args:
        original_confidence: Current confidence score
        matches: Number of validation matches
        total: Total validation attempts
        decay_factor: How much to weight original vs new (0.9 = 90% original weight)

    Returns:
        Adjusted confidence score
    """
    if total == 0:
        return original_confidence

    observed_accuracy = matches / total

    # Weighted update
    adjusted = (decay_factor * original_confidence +
                (1 - decay_factor) * observed_accuracy)

    # Additional penalty for very low accuracy
    if observed_accuracy < 0.30:
        adjusted -= 0.10

    # Bonus for very high accuracy with sufficient sample
    if observed_accuracy >= 0.85 and total >= 10:
        adjusted += 0.05

    # Clamp to valid range
    return max(0.20, min(0.98, adjusted))


# =============================================================================
# MODULE EXPORTS
# =============================================================================

__all__ = [
    # Enums and dataclasses
    "ConfidenceTier",
    "ConfidenceTierConfig",
    "ConfidenceModifier",
    "RuleValidationFeedback",

    # Configuration
    "CONFIDENCE_TIERS",
    "CLASSICAL_TEXT_AUTHORITY",
    "CONFIDENCE_MODIFIERS",

    # Functions
    "determine_confidence_tier",
    "calculate_rule_confidence",
    "get_tier_for_confidence",
    "format_confidence_display",
    "calculate_validation_adjustment",
]
