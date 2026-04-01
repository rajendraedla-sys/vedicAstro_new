"""
Confidence Tier API Routes
==========================

Exposes the 5-tier confidence system for astrological rules.

Tiers:
- Tier 1 (95%): Direct BPHS quote with shloka number
- Tier 2 (85%): Derived from BPHS principle
- Tier 3 (75%): Secondary texts (Phaladeepika, Jataka Parijata)
- Tier 4 (65%): Nadi tradition with modern validation
- Tier 5 (55%): Experience-based, needs validation
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/confidence", tags=["Confidence Tiers"])


# =============================================================================
# REQUEST/RESPONSE MODELS
# =============================================================================

class RuleConfidenceRequest(BaseModel):
    """Request to calculate confidence for a rule."""
    rule_text: str = Field(..., description="The astrological rule text")
    source_type: str = Field(
        ...,
        description="Source: bphs_direct, bphs_derived, secondary_text, nadi_validated, empirical"
    )
    citation: Optional[str] = Field(None, description="Classical text citation if available")
    validation_count: int = Field(0, description="Number of times validated against real charts")
    validation_success_rate: float = Field(0.5, description="Success rate in validations (0-1)")


class ConfidenceTierResponse(BaseModel):
    """Response with confidence tier details."""
    tier: int
    name: str
    base_confidence: float
    adjusted_confidence: float
    description: str
    criteria: List[str]


# =============================================================================
# TIER INFORMATION ENDPOINTS
# =============================================================================

@router.get("/tiers")
async def get_all_tiers():
    """
    Get all confidence tiers with their criteria.

    Returns the 5-tier system used to evaluate rule reliability.
    """
    try:
        from backend.dasha_event_confidence import CONFIDENCE_TIERS

        return {
            "tiers": {
                tier: {
                    "name": config.name,
                    "base_confidence": config.base_confidence,
                    "description": config.description,
                    "criteria": config.criteria,
                    "typical_sources": config.typical_sources
                }
                for tier, config in CONFIDENCE_TIERS.items()
            },
            "explanation": (
                "Higher tiers indicate rules with stronger classical backing. "
                "Tier 1 rules have direct BPHS quotes; Tier 5 rules are empirical "
                "observations that need validation."
            )
        }
    except Exception as e:
        logger.error(f"Error getting tiers: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tier/{tier_number}")
async def get_tier_details(tier_number: int):
    """Get details for a specific confidence tier."""
    try:
        from backend.dasha_event_confidence import CONFIDENCE_TIERS, ConfidenceTier

        tier = ConfidenceTier(tier_number)
        config = CONFIDENCE_TIERS.get(tier)

        if not config:
            raise HTTPException(status_code=404, detail=f"Tier {tier_number} not found")

        return {
            "tier": tier_number,
            "name": config.name,
            "base_confidence": config.base_confidence,
            "description": config.description,
            "criteria": config.criteria,
            "typical_sources": config.typical_sources,
            "minimum_validation_needed": config.minimum_validation_needed
        }
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid tier number. Must be 1-5.")
    except Exception as e:
        logger.error(f"Error getting tier details: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# RULE CONFIDENCE CALCULATION
# =============================================================================

@router.post("/calculate")
async def calculate_rule_confidence(request: RuleConfidenceRequest):
    """
    Calculate confidence score for a rule based on its source and validation.

    The confidence is calculated as:
    1. Base confidence from tier (based on source type)
    2. Adjustment from validation data (+/- based on success rate)
    3. Citation bonus (if classical citation provided)
    """
    try:
        from backend.dasha_event_confidence import (
            determine_confidence_tier,
            calculate_rule_confidence,
            calculate_validation_adjustment,
            CONFIDENCE_TIERS
        )

        # Determine tier from source type
        tier = determine_confidence_tier(
            source_type=request.source_type,
            has_citation=bool(request.citation)
        )

        tier_config = CONFIDENCE_TIERS[tier]
        base_confidence = tier_config.base_confidence

        # Calculate validation adjustment
        validation_adjustment = calculate_validation_adjustment(
            validation_count=request.validation_count,
            success_rate=request.validation_success_rate
        )

        # Calculate final confidence
        final_confidence = calculate_rule_confidence(
            tier=tier,
            validation_count=request.validation_count,
            validation_success_rate=request.validation_success_rate,
            has_citation=bool(request.citation)
        )

        return {
            "rule_text": request.rule_text,
            "tier": tier.value,
            "tier_name": tier_config.name,
            "base_confidence": base_confidence,
            "validation_adjustment": validation_adjustment,
            "citation_bonus": 0.02 if request.citation else 0.0,
            "final_confidence": final_confidence,
            "confidence_percentage": f"{final_confidence * 100:.1f}%",
            "interpretation": _interpret_confidence(final_confidence)
        }
    except Exception as e:
        logger.error(f"Error calculating confidence: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def _interpret_confidence(confidence: float) -> str:
    """Generate human-readable interpretation of confidence score."""
    if confidence >= 0.90:
        return "Very high confidence - Direct classical authority"
    elif confidence >= 0.80:
        return "High confidence - Strong classical backing"
    elif confidence >= 0.70:
        return "Good confidence - Supported by secondary texts"
    elif confidence >= 0.60:
        return "Moderate confidence - Nadi/traditional validation"
    elif confidence >= 0.50:
        return "Low-moderate confidence - Empirical, needs more validation"
    else:
        return "Low confidence - Requires significant validation"


# =============================================================================
# RULE TIER ASSIGNMENT
# =============================================================================

@router.post("/assign-tier")
async def assign_tier_to_rule(
    rule_hash: str = Query(..., description="Unique identifier for the rule"),
    source_type: str = Query(..., description="Source type"),
    citation: Optional[str] = Query(None, description="Classical citation")
):
    """
    Assign a confidence tier to a rule based on its source.

    Source types:
    - bphs_direct: Direct BPHS quote -> Tier 1
    - bphs_derived: Derived from BPHS -> Tier 2
    - secondary_text: Phaladeepika, Jataka Parijata -> Tier 3
    - nadi_validated: Nadi tradition validated -> Tier 4
    - empirical: Experience-based -> Tier 5
    """
    try:
        from backend.dasha_event_confidence import determine_confidence_tier, CONFIDENCE_TIERS

        tier = determine_confidence_tier(
            source_type=source_type,
            has_citation=bool(citation)
        )

        tier_config = CONFIDENCE_TIERS[tier]

        return {
            "rule_hash": rule_hash,
            "assigned_tier": tier.value,
            "tier_name": tier_config.name,
            "base_confidence": tier_config.base_confidence,
            "citation": citation,
            "status": "assigned"
        }
    except Exception as e:
        logger.error(f"Error assigning tier: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# MODIFYING LORDS INFORMATION
# =============================================================================

@router.get("/modifying-lords")
async def get_modifying_lords_info():
    """
    Get information about modifying dasha lords.

    Mars and Rahu are classified as 'modifying' rather than 'unfavorable' for
    events like marriage. They affect timing and nature of events but don't
    block them entirely.
    """
    return {
        "modifying_lords": ["Mars", "Rahu"],
        "explanation": {
            "Mars": (
                "Mars as 5th/9th lord is favorable per BPHS Ch.46. As 7th lord, "
                "it brings Manglik considerations but affects the nature/timing "
                "of marriage rather than blocking it. Mars dasha can bring "
                "passionate, action-oriented events."
            ),
            "Rahu": (
                "Per Nadi texts, Rahu in 7th/11th can indicate foreign spouse or "
                "unconventional relationships. Rahu dasha indicates unconventional "
                "paths and foreign connections, not obstacles. It modifies HOW "
                "events happen, not WHETHER they happen."
            )
        },
        "scoring": {
            "favorable_lords": "Score 0.65 - Strong positive indication",
            "modifying_lords": "Score 0.50 - Neutral, affects nature/timing",
            "unfavorable_lords": "Score 0.25 - Challenging but not blocking"
        },
        "classical_sources": [
            "BPHS Chapter 46 (Vivaha Adhyaya)",
            "Nadi Jyotish texts on Rahu effects"
        ]
    }


# =============================================================================
# DASHA EVENT RULES
# =============================================================================

@router.get("/event-rules/{event_type}")
async def get_event_rules(event_type: str):
    """
    Get dasha rules for a specific event type with confidence tiers.

    Event types: marriage, career, children, health, education, property
    """
    try:
        from backend.event_category_registry import EVENT_REGISTRY, EventCategory

        # Map string to enum
        event_map = {
            "marriage": EventCategory.MARRIAGE,
            "career": EventCategory.CAREER,
            "children": EventCategory.CHILDREN,
            "health": EventCategory.HEALTH,
            "education": EventCategory.EDUCATION,
            "property": EventCategory.PROPERTY,
            "wealth": EventCategory.WEALTH,
            "foreign": EventCategory.FOREIGN,
            "spiritual": EventCategory.SPIRITUAL
        }

        if event_type.lower() not in event_map:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown event type. Valid types: {list(event_map.keys())}"
            )

        category = event_map[event_type.lower()]
        config = EVENT_REGISTRY.get(category)

        if not config:
            raise HTTPException(status_code=404, detail="Event configuration not found")

        return {
            "event_type": event_type,
            "category": category.value,
            "favorable_lords": config.favorable_lords,
            "modifying_lords": getattr(config, 'modifying_lords', []),
            "unfavorable_lords": config.unfavorable_lords,
            "primary_houses": config.primary_houses,
            "secondary_houses": config.secondary_houses,
            "karakas": config.karakas,
            "typical_age_range": config.typical_age_range,
            "subtypes": [st.value for st in config.subtypes]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting event rules: {e}")
        raise HTTPException(status_code=500, detail=str(e))
