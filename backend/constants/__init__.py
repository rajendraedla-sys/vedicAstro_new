"""
Vedic Astrology Constants
=========================

Centralized constants for Vedic astrology calculations.
All modules should import from here for consistency.

Usage:
    from backend.constants import SIGN_LORDS, VIMSOTTARI_PERIODS
    from backend.constants.sign_lords import get_sign_lord
    from backend.constants.vimsottari import get_dasha_years
"""

from .sign_lords import (
    SIGN_LORDS,
    SIGN_NUMBERS,
    NUMBER_TO_SIGN,
    get_sign_lord,
    get_houses_ruled_by,
    NATURAL_BENEFICS,
    NATURAL_MALEFICS,
    PLANET_ABBREVIATIONS,
)

from .vimsottari import (
    VIMSOTTARI_PERIODS,
    VIMSOTTARI_SEQUENCE,
    NAKSHATRA_LORDS,
    NAKSHATRA_SEQUENCE,
    get_dasha_years,
    get_nakshatra_lord,
    TOTAL_DASHA_YEARS,
)

__all__ = [
    # Sign Lords
    "SIGN_LORDS",
    "SIGN_NUMBERS",
    "NUMBER_TO_SIGN",
    "get_sign_lord",
    "get_houses_ruled_by",
    "NATURAL_BENEFICS",
    "NATURAL_MALEFICS",
    "PLANET_ABBREVIATIONS",

    # Vimsottari
    "VIMSOTTARI_PERIODS",
    "VIMSOTTARI_SEQUENCE",
    "NAKSHATRA_LORDS",
    "NAKSHATRA_SEQUENCE",
    "get_dasha_years",
    "get_nakshatra_lord",
    "TOTAL_DASHA_YEARS",
]
