"""
Dasha Feature Extraction
========================

Extracts 100 dasha-related features:
- Mahadasha features (20)
- Antardasha features (20)
- Pratyantardasha features (20)
- Dasha relationships (40)
"""

import numpy as np
from typing import Dict, Tuple, List, Optional
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

from .constants import (
    PLANETS, PLANET_INDEX, DASHA_YEARS, DASHA_SEQUENCE,
    NAKSHATRAS, NAKSHATRA_LORDS, NAKSHATRA_SPAN,
    NATURAL_FRIENDS, NATURAL_ENEMIES
)
from .dignity_features import get_dignity_score


def get_nakshatra_from_moon(moon_longitude: float) -> Tuple[str, int, float]:
    """
    Get nakshatra information from Moon's longitude.

    Returns:
        (nakshatra_name, nakshatra_index, position_in_nakshatra)
    """
    nak_index = int(moon_longitude / NAKSHATRA_SPAN)
    nak_index = min(nak_index, 26)
    nak_name = NAKSHATRAS[nak_index]
    position = (moon_longitude % NAKSHATRA_SPAN) / NAKSHATRA_SPAN

    return nak_name, nak_index, position


def compute_dasha_at_birth(moon_longitude: float, dob: str) -> Dict:
    """
    Compute the dasha running at birth.

    Args:
        moon_longitude: Moon's longitude
        dob: Date of birth (YYYY-MM-DD)

    Returns:
        Dict with birth dasha information
    """
    nak_name, nak_index, position = get_nakshatra_from_moon(moon_longitude)
    dasha_lord = NAKSHATRA_LORDS.get(nak_name, "Ketu")

    # Remaining years of birth dasha
    total_years = DASHA_YEARS.get(dasha_lord, 7)
    elapsed_portion = position
    remaining_years = total_years * (1 - elapsed_portion)

    return {
        "birth_nakshatra": nak_name,
        "birth_dasha_lord": dasha_lord,
        "total_years": total_years,
        "remaining_years": remaining_years,
        "elapsed_years": total_years - remaining_years
    }


def get_dasha_sequence_from(start_lord: str) -> List[str]:
    """
    Get the dasha sequence starting from a given lord.
    """
    if start_lord not in DASHA_SEQUENCE:
        return DASHA_SEQUENCE

    start_idx = DASHA_SEQUENCE.index(start_lord)
    return DASHA_SEQUENCE[start_idx:] + DASHA_SEQUENCE[:start_idx]


def compute_dasha_for_date(
    moon_longitude: float,
    dob: str,
    target_date: datetime
) -> Dict:
    """
    Compute the dasha (MD-AD-PD) running at a specific date.

    Args:
        moon_longitude: Moon's longitude at birth
        dob: Date of birth (YYYY-MM-DD)
        target_date: Date for which to compute dasha

    Returns:
        Dict with mahadasha, antardasha, pratyantardasha info
    """
    try:
        birth_date = datetime.strptime(dob, "%Y-%m-%d")
    except:
        birth_date = datetime.now() - relativedelta(years=30)

    birth_info = compute_dasha_at_birth(moon_longitude, dob)

    # Calculate elapsed years from birth to target
    elapsed_days = (target_date - birth_date).days
    elapsed_years = elapsed_days / 365.25

    # Find current mahadasha
    dasha_seq = get_dasha_sequence_from(birth_info["birth_dasha_lord"])

    # First dasha has remaining years from birth
    cumulative_years = birth_info["remaining_years"]
    md_lord = birth_info["birth_dasha_lord"]
    md_start_year = 0
    md_total_years = birth_info["remaining_years"]

    if elapsed_years <= cumulative_years:
        # Still in birth dasha
        md_elapsed = elapsed_years
    else:
        # Find subsequent dasha
        for i in range(1, len(dasha_seq)):
            lord = dasha_seq[i]
            years = DASHA_YEARS.get(lord, 7)

            if cumulative_years + years > elapsed_years:
                md_lord = lord
                md_start_year = cumulative_years
                md_total_years = years
                md_elapsed = elapsed_years - cumulative_years
                break

            cumulative_years += years
        else:
            # Cycle repeats
            cycle_years = sum(DASHA_YEARS[l] for l in DASHA_SEQUENCE)
            remaining = elapsed_years % cycle_years
            return compute_dasha_for_date(moon_longitude, dob,
                                         birth_date + relativedelta(years=remaining))

    # Calculate Antardasha within Mahadasha
    ad_seq = get_dasha_sequence_from(md_lord)
    ad_cumulative = 0
    ad_lord = md_lord
    ad_elapsed = 0
    ad_total_months = 0

    for ad_planet in ad_seq:
        # AD duration = (MD years × AD years) / 120
        ad_years = (md_total_years * DASHA_YEARS.get(ad_planet, 7)) / 120
        ad_months = ad_years * 12

        if ad_cumulative + ad_years > md_elapsed:
            ad_lord = ad_planet
            ad_elapsed = (md_elapsed - ad_cumulative) * 12  # In months
            ad_total_months = ad_months
            break

        ad_cumulative += ad_years
    else:
        ad_lord = ad_seq[0]
        ad_total_months = (md_total_years * DASHA_YEARS.get(ad_lord, 7)) / 120 * 12

    # Calculate Pratyantardasha (simplified)
    pd_seq = get_dasha_sequence_from(ad_lord)
    pd_lord = pd_seq[0]

    if ad_total_months > 0:
        pd_portion = (ad_elapsed % (ad_total_months / 9)) / (ad_total_months / 9)
        pd_index = int(ad_elapsed / (ad_total_months / 9)) % 9
        pd_lord = pd_seq[pd_index] if pd_index < len(pd_seq) else pd_seq[0]

    return {
        "mahadasha": {
            "lord": md_lord,
            "total_years": md_total_years,
            "elapsed_years": md_elapsed,
            "remaining_years": md_total_years - md_elapsed
        },
        "antardasha": {
            "lord": ad_lord,
            "total_months": ad_total_months,
            "elapsed_months": ad_elapsed,
            "remaining_months": ad_total_months - ad_elapsed if ad_total_months > 0 else 0
        },
        "pratyantardasha": {
            "lord": pd_lord
        }
    }


def get_dasha_lord_relationship(lord1: str, lord2: str) -> float:
    """
    Get relationship score between two dasha lords.

    Returns:
        1.0 = friends
        0.5 = neutral
        0.0 = enemies
    """
    if lord1 == lord2:
        return 1.0

    if lord2 in NATURAL_FRIENDS.get(lord1, set()):
        return 1.0
    elif lord2 in NATURAL_ENEMIES.get(lord1, set()):
        return 0.0
    else:
        return 0.5


def extract_dasha_features(
    chart_digest: Dict,
    target_date: datetime = None,
    dob: str = None
) -> np.ndarray:
    """
    Extract dasha features for the current/target date.

    Mahadasha features (20):
    - Lord index, house, dignity, strength
    - Elapsed/remaining normalized
    - Various relationship features

    Antardasha features (20):
    - Similar to MD

    Pratyantardasha features (20):
    - Similar to AD

    Dasha relationships (40):
    - MD-AD, AD-PD, MD-PD relationships
    - Aspect/conjunction between lords

    Total: 100 features

    Args:
        chart_digest: Chart data from chart_service.compute_chart()
        target_date: Date for dasha computation (default: now)
        dob: Date of birth string

    Returns:
        numpy array of 100 float32 features
    """
    if target_date is None:
        target_date = datetime.now()

    planets_data = chart_digest.get("planets", {})

    # Get Moon longitude for dasha calculation
    moon_lon = planets_data.get("Moon", {}).get("longitude", 0.0)

    # Get DOB
    if dob is None:
        dob = chart_digest.get("dob", "1990-01-01")

    # Compute current dasha
    dasha = compute_dasha_for_date(moon_lon, dob, target_date)

    features = []

    # === MAHADASHA FEATURES (20) ===
    md_lord = dasha["mahadasha"]["lord"]
    md_data = planets_data.get(md_lord, {})

    # 1. Lord index
    features.append(PLANET_INDEX.get(md_lord, 0) / 8.0)

    # 2. Lord house
    features.append((md_data.get("house", 1) - 1) / 11.0)

    # 3. Lord dignity
    md_sign = md_data.get("sign", "Aries")
    md_degree = md_data.get("degree", 15.0)
    features.append(get_dignity_score(md_lord, md_sign, md_degree))

    # 4. Lord strength (simplified)
    features.append(get_dignity_score(md_lord, md_sign, md_degree) * 0.8 + 0.2)

    # 5. Elapsed years normalized
    md_elapsed = dasha["mahadasha"].get("elapsed_years", 0)
    md_total = dasha["mahadasha"].get("total_years", 1)
    features.append(min(md_elapsed / max(md_total, 1), 1.0))

    # 6. Remaining years normalized
    features.append(min(dasha["mahadasha"].get("remaining_years", 0) / max(md_total, 1), 1.0))

    # Pad to 20 features
    for _ in range(14):
        features.append(0.0)

    # === ANTARDASHA FEATURES (20) ===
    ad_lord = dasha["antardasha"]["lord"]
    ad_data = planets_data.get(ad_lord, {})

    features.append(PLANET_INDEX.get(ad_lord, 0) / 8.0)
    features.append((ad_data.get("house", 1) - 1) / 11.0)

    ad_sign = ad_data.get("sign", "Aries")
    ad_degree = ad_data.get("degree", 15.0)
    features.append(get_dignity_score(ad_lord, ad_sign, ad_degree))
    features.append(get_dignity_score(ad_lord, ad_sign, ad_degree) * 0.8 + 0.2)

    ad_elapsed = dasha["antardasha"].get("elapsed_months", 0)
    ad_total = dasha["antardasha"].get("total_months", 1)
    features.append(min(ad_elapsed / max(ad_total, 1), 1.0))
    features.append(min(dasha["antardasha"].get("remaining_months", 0) / max(ad_total, 1), 1.0))

    for _ in range(14):
        features.append(0.0)

    # === PRATYANTARDASHA FEATURES (20) ===
    pd_lord = dasha["pratyantardasha"]["lord"]
    pd_data = planets_data.get(pd_lord, {})

    features.append(PLANET_INDEX.get(pd_lord, 0) / 8.0)
    features.append((pd_data.get("house", 1) - 1) / 11.0)

    pd_sign = pd_data.get("sign", "Aries")
    pd_degree = pd_data.get("degree", 15.0)
    features.append(get_dignity_score(pd_lord, pd_sign, pd_degree))
    features.append(get_dignity_score(pd_lord, pd_sign, pd_degree) * 0.8 + 0.2)

    for _ in range(16):
        features.append(0.0)

    # === DASHA RELATIONSHIPS (40) ===
    # MD-AD relationship
    features.append(get_dasha_lord_relationship(md_lord, ad_lord))

    # AD-PD relationship
    features.append(get_dasha_lord_relationship(ad_lord, pd_lord))

    # MD-PD relationship
    features.append(get_dasha_lord_relationship(md_lord, pd_lord))

    # Check if dasha lords aspect each other
    md_house = md_data.get("house", 1)
    ad_house = ad_data.get("house", 1)
    house_diff = abs(md_house - ad_house)
    if house_diff > 6:
        house_diff = 12 - house_diff
    features.append(1.0 if house_diff in [0, 6] else 0.0)  # Conjunction or opposition

    # Check if dasha lords are conjunct
    features.append(1.0 if md_house == ad_house else 0.0)

    # Pad to 40
    for _ in range(35):
        features.append(0.0)

    return np.array(features, dtype=np.float32)


def get_dasha_summary(chart_digest: Dict, target_date: datetime = None, dob: str = None) -> Dict:
    """
    Get human-readable dasha summary.
    """
    if target_date is None:
        target_date = datetime.now()

    planets_data = chart_digest.get("planets", {})
    moon_lon = planets_data.get("Moon", {}).get("longitude", 0.0)

    if dob is None:
        dob = chart_digest.get("dob", "1990-01-01")

    dasha = compute_dasha_for_date(moon_lon, dob, target_date)

    summary = {
        "current_dasha": {
            "mahadasha": dasha["mahadasha"]["lord"],
            "antardasha": dasha["antardasha"]["lord"],
            "pratyantardasha": dasha["pratyantardasha"]["lord"],
            "period_string": f"{dasha['mahadasha']['lord']}-{dasha['antardasha']['lord']}-{dasha['pratyantardasha']['lord']}"
        },
        "mahadasha_details": {
            "lord": dasha["mahadasha"]["lord"],
            "total_years": round(dasha["mahadasha"]["total_years"], 1),
            "elapsed_years": round(dasha["mahadasha"]["elapsed_years"], 1),
            "remaining_years": round(dasha["mahadasha"]["remaining_years"], 1),
            "house": planets_data.get(dasha["mahadasha"]["lord"], {}).get("house", 1)
        },
        "antardasha_details": {
            "lord": dasha["antardasha"]["lord"],
            "total_months": round(dasha["antardasha"]["total_months"], 1),
            "elapsed_months": round(dasha["antardasha"]["elapsed_months"], 1)
        },
        "relationships": {
            "md_ad": "friend" if get_dasha_lord_relationship(dasha["mahadasha"]["lord"], dasha["antardasha"]["lord"]) > 0.7 else "neutral" if get_dasha_lord_relationship(dasha["mahadasha"]["lord"], dasha["antardasha"]["lord"]) > 0.3 else "enemy"
        }
    }

    return summary
