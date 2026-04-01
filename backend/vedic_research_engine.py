"""
Vedic Research Engine — 5-Question Framework with Age/Context Awareness.

Implements all 5 scoring algorithms from vedic_framework_v2_master.html as
pure rule-based computations (no LLM). Produces verifiable predictions that:
  1. Pre-check chart accuracy before BTR
  2. Inject ground truth into LLM prompts
  3. Power chat proactive insights
  4. Serve as feedback targets for learning

Usage:
    engine = VedicResearchEngine(chart_data, dob="1990-05-15", gender="male")
    results = engine.analyze_all()
    # → {q1_foreign, q2_career, q3_direction, q4_children, q5_partner, meta}
"""

import logging
import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import date, datetime
from pathlib import Path

logger = logging.getLogger(__name__)

# ── Constants ──────────────────────────────────────────────────────────────

SIGNS = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
         'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']

SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
    "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
    "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
    "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}

PLANET_DIRECTION = {
    'Sun': 'East', 'Moon': 'Northwest', 'Mars': 'South', 'Mercury': 'North',
    'Jupiter': 'Northeast', 'Venus': 'Southeast', 'Saturn': 'West',
    'Rahu': 'Southwest', 'Ketu': 'Northwest'
}

PLANET_CHILDREN_COUNT = {
    'Sun': 1, 'Moon': 4, 'Mars': 3, 'Mercury': 2, 'Jupiter': 3,
    'Venus': 5, 'Saturn': 1, 'Rahu': 0, 'Ketu': 0
}

SIGN_GENDER = {}
for s in ['Aries', 'Gemini', 'Leo', 'Libra', 'Sagittarius', 'Aquarius']:
    SIGN_GENDER[s] = 'male'
for s in ['Taurus', 'Cancer', 'Virgo', 'Scorpio', 'Capricorn', 'Pisces']:
    SIGN_GENDER[s] = 'female'

PLANET_GENDER = {
    'Sun': 'male', 'Moon': 'female', 'Mars': 'male', 'Mercury': 'neutral',
    'Jupiter': 'male', 'Venus': 'female', 'Saturn': 'neutral',
    'Rahu': 'male', 'Ketu': 'neutral'
}

DISSOLUTION_NAKSHATRAS = ['Mula', 'Ardra', 'Ashlesha', 'Krittika']

WEALTH_NAKSHATRAS = [
    'Rohini', 'Dhanishtha', 'Uttara Phalguni',
    'Purva Phalguni', 'Magha', 'Pushya'
]

H5_POSITION_MOD = {1: +1, 5: +2, 9: +1, 11: +1, 6: -1, 8: -1, 12: -2}

# BAV strength thresholds
BAV_THRESHOLDS = {
    'exceptional': 36, 'excellent': 32, 'strong': 28,
    'average': 24, 'weak': 20, 'chronic': 0
}

# BAV → prediction language (from framework reference)
BAV_LANGUAGE = {
    'exceptional': "Primary life channel — flows most naturally",
    'excellent': "Strongly supported",
    'strong': "Good support with moderate effort",
    'average': "Works but needs dasha activation",
    'weak': "Requires exceptional effort",
    'chronic': "Structural challenge in this domain",
}

# Gochara — Jupiter transit from Moon
JUPITER_FROM_MOON = {
    1: 'good', 2: 'mixed', 3: 'mixed', 4: 'good', 5: 'excellent',
    6: 'bad', 7: 'good', 8: 'bad', 9: 'excellent', 10: 'mixed',
    11: 'excellent', 12: 'bad'
}

# Nakshatra profession hints (from framework, for partner Q5)
NAKSHATRA_PROFESSIONS = {
    'Magha': 'Government, authority, institutional leadership, heritage',
    'Rohini': 'Beauty, luxury, real estate, food, arts, agriculture',
    'Pushya': 'Finance, government, healthcare, nurturing professions',
    'Hasta': 'Craftsmanship, precision trades, healthcare, astrology',
    'Anuradha': 'Research, psychology, social work, investigative fields',
    'Vishakha': 'Law, advocacy, goal-driven professional achievement',
    'Purva Ashadha': 'Philosophy, publishing, academic, spiritual guidance',
    'Dhanishtha': 'Engineering, music, real estate, physical sciences',
    'Punarvasu': 'Teaching, counselling, writing, advisory roles',
    'Uttara Phalguni': 'Business contracts, patronage, social institutions',
    'Ashwini': 'Medical, healing, fast-paced fields, transport',
    'Bharani': 'Creative arts, transformation fields, birth/death services',
    'Krittika': 'Fire-related, cooking, military, precision work',
    'Mrigashira': 'Research, exploration, textiles, questing professions',
    'Ardra': 'Technology, destruction/renewal fields, storm chasing',
    'Ashlesha': 'Psychology, occult, pharmacy, strategic fields',
    'Purva Phalguni': 'Entertainment, luxury, creative partnerships',
    'Chitra': 'Architecture, design, fashion, precision engineering',
    'Swati': 'Trade, diplomacy, independent business, travel',
    'Jyeshtha': 'Senior leadership, military, protective services',
    'Mula': 'Philosophy, research, herbalism, radical fields',
    'Uttara Ashadha': 'Government, long-term projects, universal service',
    'Shravana': 'Education, media, knowledge transmission, counselling',
    'Shatabhisha': 'Research, unconventional healing, technology, space',
    'Purva Bhadrapada': 'Funeral services, transformation, intense fields',
    'Uttara Bhadrapada': 'Spiritual counselling, rain/water, deep wisdom',
    'Revati': 'Travel, safe passage, nourishment, compassion fields',
}

# Nakshatra period texture keywords (for 7-layer method)
NAKSHATRA_TEXTURE = {
    'Ashwini': 'New beginnings, speed, fast starts',
    'Bharani': 'Transformation, extremes, birth-death themes',
    'Krittika': 'Sharp clarity, purification, cutting through',
    'Rohini': 'Material nourishment, abundance, fertility',
    'Mrigashira': 'Searching, questing, intellectual curiosity',
    'Ardra': 'Storm, grief, destruction before renewal',
    'Punarvasu': 'Return of light, restoration, second chances',
    'Pushya': 'Nourishment, tradition, structured nurturing',
    'Ashlesha': 'Penetrating strategy, hidden mastery, psychology',
    'Magha': 'Royal authority, ancestral recognition, power through lineage',
    'Purva Phalguni': 'Creative pleasure, partnership joy, luxury',
    'Uttara Phalguni': 'Service contracts, patronage, official agreements',
    'Hasta': 'Skill, craftsmanship, healing hands',
    'Chitra': 'Precision, architectural vision, beauty creation',
    'Swati': 'Independence, diplomacy, self-determination',
    'Vishakha': 'Ambition, determination, forked path',
    'Anuradha': 'Loyal friendship, devotion, perseverance',
    'Jyeshtha': 'Senior authority, protection, elder wisdom',
    'Mula': 'Root-cutting, radical truth, dissolution of old',
    'Purva Ashadha': 'Early victory, invincible confidence, idealism',
    'Uttara Ashadha': 'Late but permanent victory, earned triumph',
    'Shravana': 'Listening, walking the right path, learning',
    'Dhanishtha': 'Material abundance, rhythm, wealth through discipline',
    'Shatabhisha': 'Hundred healers, hidden knowledge, solitary wisdom',
    'Purva Bhadrapada': 'Passionate transformation, intense sacrifice',
    'Uttara Bhadrapada': 'Deep wisdom, withdrawal, compassion',
    'Revati': 'Completion, safe journey, transcendence',
}


def _get_house_lord(house: int, lagna: str) -> str:
    """Get the lord planet of a house for the given lagna."""
    lagna_idx = SIGNS.index(lagna) if lagna in SIGNS else 0
    house_sign = SIGNS[(lagna_idx + house - 1) % 12]
    return SIGN_LORDS.get(house_sign, "Sun")


def _safe_int(val, default=0) -> int:
    """Safely convert to int."""
    try:
        return int(val)
    except (TypeError, ValueError):
        return default


def _get_sav(chart: dict) -> dict:
    """Get sarvashtakavarga scores, handling different formats."""
    astk = chart.get('ashtakavarga', {})
    sav = astk.get('sarvashtakavarga', {})
    if sav:
        return sav
    # Compute SAV from per-planet BAV if available
    bav = astk.get('bhinnashtakavarga', astk)
    if not bav:
        return {}
    computed = {}
    for h in range(1, 13):
        key = str(h)
        hkey = f'house_{h}'
        total = 0
        count = 0
        for planet, scores in bav.items():
            if isinstance(scores, dict):
                val = scores.get(key, scores.get(hkey, 0))
                total += _safe_int(val)
                count += 1
        if count:
            computed[key] = total
    return computed


def _get_bbav(chart: dict) -> dict:
    """Get bhinnashtakavarga (per-planet BAV)."""
    astk = chart.get('ashtakavarga', {})
    return astk.get('bhinnashtakavarga', astk)


def _get_planet_house(chart: dict, planet: str) -> int:
    """Get house number of a planet."""
    p = chart.get('planets', {}).get(planet, {})
    return _safe_int(p.get('house', 0))


def _get_house_occupants(chart: dict, house_num: int) -> list:
    """Get planets occupying a house."""
    houses = chart.get('houses', {})
    h = houses.get(str(house_num), houses.get(house_num, {}))
    if isinstance(h, dict):
        return h.get('planets', [])
    # Fallback: scan planets
    result = []
    for name, data in chart.get('planets', {}).items():
        if isinstance(data, dict) and _safe_int(data.get('house', 0)) == house_num:
            if name not in ('Lagna',):
                result.append(name)
    return result


def _get_karakas(chart: dict) -> dict:
    """Get Jaimini karakas dict."""
    return chart.get('jaimini_karakas', {})


def _get_karaka_planet(chart: dict, karaka_key: str) -> str:
    """Get the planet for a specific Jaimini karaka."""
    karakas = _get_karakas(chart)
    k = karakas.get(karaka_key, {})
    if isinstance(k, dict):
        return k.get('planet', '')
    return str(k) if k else ''


def _get_navamsa(chart: dict, planet: str) -> dict:
    """Get D9 navamsa data for a planet."""
    nav = chart.get('navamsa', {}).get('positions', {})
    return nav.get(planet, {})


def _get_dasha_lords(chart: dict) -> Tuple[str, str, str]:
    """Get current MD, AD, PD lords."""
    ad = chart.get('active_dasha', {})
    md = ad.get('maha_dasha', ad.get('mahadasha', ''))
    antard = ad.get('antar_dasha', ad.get('antardasha', ''))
    pd = ad.get('pratyantardasha', ad.get('pratyantar_dasha', ''))
    return md, antard, pd


def _get_yogakarakas(chart: dict) -> list:
    """Get yogakaraka planets from dasha table or chart data."""
    dt = chart.get('dasha_table', {})
    yks = dt.get('yogakarakas', [])
    if yks:
        return yks
    # Fallback: compute from lagna
    lagna = chart.get('lagna', '')
    YOGAKARAKAS = {
        'Aries': [], 'Taurus': ['Saturn'], 'Gemini': [],
        'Cancer': ['Mars'], 'Leo': ['Mars'], 'Virgo': [],
        'Libra': ['Saturn'], 'Scorpio': [], 'Sagittarius': [],
        'Capricorn': ['Venus'], 'Aquarius': ['Venus'], 'Pisces': []
    }
    return YOGAKARAKAS.get(lagna, [])


# ══════════════════════════════════════════════════════════════════════════════
# Q1: FOREIGN SETTLEMENT (v2)
# ══════════════════════════════════════════════════════════════════════════════

def q1_foreign_settlement(chart: dict) -> dict:
    """Score foreign settlement potential using v2 algorithm.

    Returns: {score, verdict, triple_perm, reasons, citizenship_windows,
              duration_type, confidence}
    """
    lagna = chart.get('lagna', '')
    planets = chart.get('planets', {})
    sav = _get_sav(chart)

    AmK = _get_karaka_planet(chart, 'amatyakaraka')
    Ketu_nak = planets.get('Ketu', {}).get('nakshatra', '')

    H3 = _safe_int(sav.get('3', 0))
    H4 = _safe_int(sav.get('4', 0))
    H9 = _safe_int(sav.get('9', 0))
    H12 = _safe_int(sav.get('12', 0))

    H4_lord = _get_house_lord(4, lagna)
    H12_lord = _get_house_lord(12, lagna)
    H4_lord_house = _get_planet_house(chart, H4_lord)
    Rahu_house = _get_planet_house(chart, 'Rahu')
    AmK_house = _get_planet_house(chart, AmK) if AmK else 0
    H12_occ = _get_house_occupants(chart, 12)
    H12_lord_house = _get_planet_house(chart, H12_lord)

    score = 0
    reasons = []

    # Section A: Structural indicators
    if H12 >= 32:
        score += 2; reasons.append(f'H12 SAV={H12} >= 32 excellent +2')
    elif H12 >= 27:
        score += 1; reasons.append(f'H12 SAV={H12} >= 27 strong +1')

    if H9 >= 28:
        score += 1; reasons.append(f'H9 SAV={H9} >= 28 dharma/travel +1')

    if H12_occ:
        score += 1; reasons.append(f'H12 occupied by {",".join(H12_occ)} +1')

    if H12_lord_house in [1, 9, 12]:
        score += 2; reasons.append(f'H12 lord {H12_lord} in H{H12_lord_house} +2')

    if Rahu_house in [9, 12]:
        score += 2; reasons.append(f'Rahu in H{Rahu_house} foreign karaka +2')

    if AmK and AmK_house == 12:
        score += 2; reasons.append(f'AmK {AmK} in H12 career=foreign +2')

    # Section B: v2 permanence indicators
    if H3 >= 30:
        score += 2; reasons.append(f'H3 SAV={H3} >= 30 foreign home excellent +2')
    elif H3 >= 25:
        score += 1; reasons.append(f'H3 SAV={H3} >= 25 foreign home strong +1')

    if H4_lord_house in [9, 12]:
        score += 2; reasons.append(f'H4 lord {H4_lord} in H{H4_lord_house} home via foreign +2')
    elif H4_lord_house == 11:
        score += 1; reasons.append(f'H4 lord {H4_lord} in H11 home via networks +1')

    if H4 >= 33:
        score += 1; reasons.append(f'H4 SAV={H4} >= 33 PERMANENT home quality +1')

    if Ketu_nak in DISSOLUTION_NAKSHATRAS:
        score += 1; reasons.append(f'Ketu in {Ketu_nak} root-cutting migration +1')

    # Triple-permanent check
    triple_perm = (H3 >= 27 and H12 >= 27 and H4 >= 30)

    # Verdict
    if score >= 8 or triple_perm:
        verdict = "PERMANENT SETTLEMENT"
        duration = "Full settlement, citizenship highly probable"
    elif score >= 6:
        verdict = "STRONG LONG-TERM"
        duration = "5+ year residency, PR/citizenship path"
    elif score >= 4:
        verdict = "EXTENDED STAYS"
        duration = "2-4 year stints, possible relocation"
    elif score >= 2:
        verdict = "REGULAR TRAVEL"
        duration = "Frequent international, months at a time"
    else:
        verdict = "LOCAL"
        duration = "Domestic orientation dominates"

    # Citizenship timing: check dasha table for Formula A/B
    citizenship_windows = _find_citizenship_windows(chart, lagna)

    # Migration timing check (Gap #14)
    migration_windows = _find_migration_timing(chart)

    return {
        'score': score,
        'verdict': verdict,
        'triple_perm': triple_perm,
        'duration_type': duration,
        'reasons': reasons,
        'citizenship_windows': citizenship_windows,
        'migration_timing': migration_windows,
        'bav_detail': {'H3': H3, 'H4': H4, 'H9': H9, 'H12': H12},
        'confidence': 'HIGH' if score >= 6 else 'MODERATE' if score >= 3 else 'LOW',
    }


def _find_citizenship_windows(chart: dict, lagna: str) -> list:
    """Find dasha windows matching citizenship Formula A or B."""
    windows = []
    H12_lord = _get_house_lord(12, lagna)
    H4_lord = _get_house_lord(4, lagna)
    H7_lord = _get_house_lord(7, lagna)
    H9_lord = _get_house_lord(9, lagna)

    # Scan dasha table for matches
    dt = chart.get('dasha_table', {})
    mahadashas = dt.get('mahadashas', [])
    if not mahadashas:
        # Check active dasha only
        md, ad, pd = _get_dasha_lords(chart)
        if md == H12_lord and ad == H4_lord:
            windows.append({
                'formula': 'A',
                'label': f'{md} MD + {ad} AD = foreign country becomes home',
                'period': 'current'
            })
        return windows

    for maha in mahadashas:
        md_lord = maha.get('lord', maha.get('planet', ''))
        for antar in maha.get('antardashas', []):
            ad_lord = antar.get('lord', antar.get('planet', ''))
            # Formula A: H12 lord MD + H4 lord AD
            if md_lord == H12_lord and ad_lord == H4_lord:
                windows.append({
                    'formula': 'A',
                    'label': f'{md_lord} MD + {ad_lord} AD = foreign country becomes home',
                    'start': antar.get('start_date', ''),
                    'end': antar.get('end_date', ''),
                })
            # Formula B: H7 lord as PD in H12/H9 MD (simplified — check AD level)
            if md_lord in [H12_lord, H9_lord] and ad_lord == H7_lord:
                h7_nav = _get_navamsa(chart, H7_lord)
                h7_peak = (h7_nav.get('d9_dignity', '') in ['exalted', 'own'] or
                           h7_nav.get('is_vargottama', False) or
                           h7_nav.get('is_pushkara', False))
                if h7_peak:
                    windows.append({
                        'formula': 'B',
                        'label': f'{H7_lord} (D9 strong) AD in {md_lord} MD = official foreign recognition',
                        'start': antar.get('start_date', ''),
                        'end': antar.get('end_date', ''),
                    })

    return windows


def _find_migration_timing(chart: dict) -> list:
    """Find dasha windows with migration potential (Gap #14 from BTRarch).
    Ketu dissolution nakshatra MD + Rahu AD = classic nodal migration.
    """
    results = []
    planets = chart.get('planets', {})
    Ketu_nak = planets.get('Ketu', {}).get('nakshatra', '')
    Rahu_house = _get_planet_house(chart, 'Rahu')

    dt = chart.get('dasha_table', {})
    for maha in dt.get('mahadashas', []):
        md_lord = maha.get('lord', maha.get('planet', ''))
        for antar in maha.get('antardashas', []):
            ad_lord = antar.get('lord', antar.get('planet', ''))

            signal = None
            if md_lord == 'Ketu' and Ketu_nak in DISSOLUTION_NAKSHATRAS:
                if ad_lord == 'Rahu':
                    signal = 'HIGH: Ketu dissolution nak MD + Rahu AD = classic nodal migration'
                else:
                    signal = f'MODERATE: Ketu {Ketu_nak} MD = root-cutting migration tendency'
            elif ad_lord in ['Rahu', 'Ketu'] and Rahu_house in [9, 12]:
                signal = f'MODERATE: {ad_lord} AD with Rahu in H{Rahu_house}'

            if signal:
                results.append({
                    'signal': signal,
                    'md': md_lord, 'ad': ad_lord,
                    'start': antar.get('start_date', ''),
                    'end': antar.get('end_date', ''),
                })

    return results[:5]


# ══════════════════════════════════════════════════════════════════════════════
# 7-LAYER DASHA PERIOD RATING (from framework 7-layer method)
# ══════════════════════════════════════════════════════════════════════════════

def rate_dasha_period_7layer(chart: dict, md_lord: str, ad_lord: str,
                              topic: str = 'general') -> dict:
    """Apply the 7-layer method to rate a dasha period.

    7 questions per period:
    1. PLACEMENT: houses ruled + natal position
    2. DIGNITY: shadbala + D9 override
    3. BAV: score in relevant houses
    4. KARAKA: Jaimini karaka role
    5. YOGA: part of any yoga
    6. NAKSHATRA: qualitative texture
    7. GOCHARA: Jupiter/Saturn transit modifier

    Returns: {stars (1-5), factors[], delivery_pct, nakshatra_texture}
    """
    lagna = chart.get('lagna', '')
    planets = chart.get('planets', {})
    shadbala = chart.get('shadbala', {})
    bbav = _get_bbav(chart)
    yks = _get_yogakarakas(chart)
    yogas = chart.get('yogas', [])

    # Focus on AD lord (most specific for timing)
    planet = ad_lord
    p_data = planets.get(planet, {})
    factors = []
    score = 0  # 0-15 raw, mapped to 1-5 stars

    # Layer 1: PLACEMENT
    p_house = _safe_int(p_data.get('house', 0))
    p_sign = p_data.get('sign', '')
    houses_ruled = []
    for h in range(1, 13):
        if _get_house_lord(h, lagna) == planet:
            houses_ruled.append(h)
    kendra = [1, 4, 7, 10]
    trikona = [1, 5, 9]
    dusthana = [6, 8, 12]
    if p_house in kendra or p_house in trikona:
        score += 2; factors.append(f'{planet} in H{p_house} (kendra/trikona)')
    elif p_house in dusthana:
        score -= 1; factors.append(f'{planet} in H{p_house} (dusthana)')
    else:
        score += 1; factors.append(f'{planet} in H{p_house}')

    # Layer 2: DIGNITY — shadbala + D9 override
    p_sb = shadbala.get(planet, shadbala.get('planets', {}).get(planet, {}))
    sb_cat = p_sb.get('strength_category', '') if isinstance(p_sb, dict) else ''
    nav = _get_navamsa(chart, planet)
    d9_dignity = nav.get('d9_dignity', '')
    is_varg = nav.get('is_vargottama', False)
    is_push = nav.get('is_pushkara', False)
    is_mrityu = nav.get('is_mrityu_bhaga', False)

    # D9 override rules (from framework)
    delivery_pct = 50  # baseline
    if sb_cat == 'very_weak':
        delivery_pct = 30
    elif sb_cat == 'weak':
        delivery_pct = 40
    elif sb_cat == 'strong':
        delivery_pct = 70
        score += 1
    elif sb_cat == 'very_strong':
        delivery_pct = 85
        score += 2

    # D9 overrides
    if is_push:
        delivery_pct = max(delivery_pct, 90); score += 2
        factors.append(f'{planet} PUSHKARA in D9 (~90% delivery)')
    elif is_varg:
        delivery_pct = max(delivery_pct, 85); score += 2
        factors.append(f'{planet} VARGOTTAMA (~85% confirmed delivery)')
    elif d9_dignity == 'exalted':
        delivery_pct = max(delivery_pct, 80); score += 2
        factors.append(f'{planet} D9 exalted (~80% delivery)')
    elif d9_dignity == 'own':
        delivery_pct = max(delivery_pct, 75); score += 1
        factors.append(f'{planet} D9 own sign (~75%)')

    if is_mrityu:
        factors.append(f'{planet} MRITYU BHAGA — gains with hidden danger')
        score -= 1

    # Layer 3: BAV in relevant houses
    p_bav = bbav.get(planet, {}) if isinstance(bbav, dict) else {}
    TOPIC_HOUSES = {
        'career': [10], 'marriage': [7], 'children': [5],
        'wealth': [2, 11], 'health': [1, 6], 'foreign': [9, 12],
        'property': [4], 'relocation': [4, 12], 'education': [4, 5, 9],
        'spiritual': [8, 12], 'parents': [4, 9],
        'general': houses_ruled[:2] if houses_ruled else [1],
    }
    topic_houses = TOPIC_HOUSES.get(topic, TOPIC_HOUSES['general'])
    for h in topic_houses:
        bav_val = _safe_int(p_bav.get(str(h), p_bav.get(f'house_{h}', 0)))
        if bav_val >= 5:
            score += 1; factors.append(f'{planet} BAV in H{h}={bav_val} (good)')
        elif bav_val <= 3:
            score -= 1; factors.append(f'{planet} BAV in H{h}={bav_val} (weak)')

    # Layer 4: KARAKA role
    karaka_roles = []
    for kname in ['atmakaraka', 'amatyakaraka', 'darakaraka', 'putrakaraka']:
        kp = _get_karaka_planet(chart, kname)
        if kp == planet:
            karaka_roles.append(kname)
    if karaka_roles:
        score += 1; factors.append(f'{planet} is {", ".join(karaka_roles)}')

    # Layer 5: YOGA participation
    planet_yogas = [y for y in yogas if isinstance(y, dict) and planet in str(y.get('planets', y.get('involved', '')))]
    if planet_yogas:
        score += 1; factors.append(f'{planet} in {len(planet_yogas)} yoga(s)')

    # Layer 6: NAKSHATRA texture
    nak = p_data.get('nakshatra', '')
    texture = NAKSHATRA_TEXTURE.get(nak, '')
    if texture:
        factors.append(f'Nakshatra {nak}: {texture}')

    # Layer 7: GOCHARA — Jupiter transit from Moon
    moon_house = _get_planet_house(chart, 'Moon')
    gochara = chart.get('gochara', {})
    jup_from_moon = _safe_int(gochara.get('jupiter_from_moon', 0))
    sat_from_moon = _safe_int(gochara.get('saturn_from_moon', 0))

    if jup_from_moon:
        jup_quality = JUPITER_FROM_MOON.get(jup_from_moon, 'mixed')
        if jup_quality == 'excellent':
            score += 1; factors.append(f'Jupiter transit H{jup_from_moon} from Moon (excellent)')
        elif jup_quality == 'bad':
            score -= 1; factors.append(f'Jupiter transit H{jup_from_moon} from Moon (unfavorable)')

    # Is yogakaraka?
    is_yk = planet in yks
    if is_yk:
        score += 2; factors.append(f'{planet} is YOGAKARAKA')

    # Map raw score to 1-5 stars
    if score >= 8 or (is_yk and delivery_pct >= 80):
        stars = 5
    elif score >= 5:
        stars = 4
    elif score >= 2:
        stars = 3
    elif score >= 0:
        stars = 2
    else:
        stars = 1

    STAR_LANGUAGE = {
        5: "flows naturally, comes toward you",
        4: "good with moderate effort, largely supported",
        3: "mixed, requires navigation",
        2: "genuinely difficult, challenges present",
        1: "holding pattern, avoid major decisions",
    }

    return {
        'stars': stars,
        'star_display': '★' * stars + '☆' * (5 - stars),
        'language': STAR_LANGUAGE[stars],
        'delivery_pct': delivery_pct,
        'factors': factors,
        'nakshatra_texture': texture,
        'is_yogakaraka': is_yk,
        'ad_lord': ad_lord,
        'md_lord': md_lord,
    }


def classify_bav(score: int) -> dict:
    """Classify a SAV BAV score with prediction language (Gap #20)."""
    if score >= 36:
        return {'level': 'exceptional', 'language': BAV_LANGUAGE['exceptional']}
    elif score >= 32:
        return {'level': 'excellent', 'language': BAV_LANGUAGE['excellent']}
    elif score >= 28:
        return {'level': 'strong', 'language': BAV_LANGUAGE['strong']}
    elif score >= 24:
        return {'level': 'average', 'language': BAV_LANGUAGE['average']}
    elif score >= 20:
        return {'level': 'weak', 'language': BAV_LANGUAGE['weak']}
    else:
        return {'level': 'chronic', 'language': BAV_LANGUAGE['chronic']}


# ══════════════════════════════════════════════════════════════════════════════
# Q2: CAREER PROMOTION WINDOWS
# ══════════════════════════════════════════════════════════════════════════════

def q2_career_promotion(chart: dict) -> dict:
    """Identify career promotion windows and career ceiling.

    Returns: {promotion_windows, career_ceiling, career_domain, current_period, confidence}
    """
    lagna = chart.get('lagna', '')
    H10_lord = _get_house_lord(10, lagna)
    H11_lord = _get_house_lord(11, lagna)
    AmK = _get_karaka_planet(chart, 'amatyakaraka')
    yks = _get_yogakarakas(chart)
    bbav = _get_bbav(chart)
    sav = _get_sav(chart)

    # Current period check
    md, ad, pd = _get_dasha_lords(chart)
    current = _check_promotion_window(md, ad, pd, H10_lord, H11_lord, AmK, yks, bbav)

    # Scan dasha table for future windows
    promotion_windows = []
    dt = chart.get('dasha_table', {})
    for maha in dt.get('mahadashas', []):
        md_lord = maha.get('lord', maha.get('planet', ''))
        for antar in maha.get('antardashas', []):
            ad_lord = antar.get('lord', antar.get('planet', ''))
            result = _check_promotion_window(md_lord, ad_lord, '', H10_lord, H11_lord, AmK, yks, bbav)
            if result['score'] >= 3:
                promotion_windows.append({
                    'md': md_lord, 'ad': ad_lord,
                    'start': antar.get('start_date', ''),
                    'end': antar.get('end_date', ''),
                    **result,
                })

    # Career ceiling
    ceiling = _compute_career_ceiling(chart, lagna)

    # Career domain from AmK
    amk_data = chart.get('jaimini_karakas', {}).get('amatyakaraka', {})
    career_domain = amk_data.get('career_indications', '') if isinstance(amk_data, dict) else ''

    H10_bav = _safe_int(sav.get('10', 0))
    H9_bav = _safe_int(sav.get('9', 0))
    H12_bav = _safe_int(sav.get('12', 0))

    # Primary career channel — highest BAV among H9, H10, H12
    channels = {'H10 (career)': H10_bav, 'H9 (fortune/dharma)': H9_bav, 'H12 (foreign/service)': H12_bav}
    primary_channel = max(channels, key=channels.get)

    # Also compute 7-layer timing windows (age-filtered, past + future)
    timing_windows = _find_dasha_timing_windows(chart, lagna, 'career')

    return {
        'current_period': current,
        'promotion_windows': sorted(promotion_windows, key=lambda w: -w['score'])[:5],
        'timing_windows': timing_windows,
        'career_ceiling': ceiling,
        'career_domain': career_domain,
        'primary_channel': primary_channel,
        'channel_scores': channels,
        'H10_BAV': H10_bav,
        'confidence': 'HIGH' if len(promotion_windows) >= 2 else 'MODERATE',
    }


def _check_promotion_window(md, ad, pd, H10_lord, H11_lord, AmK, yks, bbav) -> dict:
    """Check 6-condition promotion scoring for a dasha period."""
    conditions = {}
    conditions['H10_lord_active'] = H10_lord in [md, ad, pd]
    conditions['YK_active'] = any(yk in [ad, pd] for yk in yks) if yks else False
    conditions['Sun_active'] = 'Sun' in [ad, pd]
    conditions['AmK_active'] = AmK in [md, ad, pd] if AmK else False

    # BAV check for AD lord in H10
    ad_bav = {}
    if isinstance(bbav, dict) and ad:
        ad_bav = bbav.get(ad, {})
    bav_h10 = _safe_int(ad_bav.get('10', ad_bav.get('house_10', 0)))
    conditions['AD_BAV_H10_good'] = bav_h10 >= 5

    conditions['H11_lord_active'] = H11_lord in [ad, pd]

    score = sum(conditions.values())

    if score >= 4:
        level = "STRONG PROMOTION WINDOW"
    elif score >= 3:
        level = "Moderate recognition/advancement"
    elif score >= 2:
        level = "Minor career progress"
    else:
        level = "Maintenance phase"

    return {'score': score, 'level': level, 'conditions_met': [k for k, v in conditions.items() if v]}


def _compute_career_ceiling(chart: dict, lagna: str) -> str:
    """Determine career ceiling from AK house + AmK + H10 lord D9."""
    ak = chart.get('atmakaraka', chart.get('atmakaraka_analysis', {}))
    ak_house = _safe_int(ak.get('d1_house', ak.get('house', 0)))
    H10_lord = _get_house_lord(10, lagna)
    h10_nav = _get_navamsa(chart, H10_lord)
    h10_d9 = h10_nav.get('d9_dignity', '')
    yks = _get_yogakarakas(chart)

    if ak_house in [1, 5, 9, 10] and h10_d9 in ['exalted', 'own']:
        return "Senior leadership / institutional authority possible"
    elif ak_house == 11 and H10_lord in yks:
        return "High income + network authority / entrepreneurial peak"
    elif ak_house in [9, 3]:
        return "Wisdom authority / advisory / publishing / knowledge domain"
    elif ak_house in [4, 7]:
        return "Mid-senior through partnerships and service relationships"
    else:
        return "Specialist/expert recognition — depth over hierarchy"


# ══════════════════════════════════════════════════════════════════════════════
# Q3: DIRECTION OF SETTLEMENT
# ══════════════════════════════════════════════════════════════════════════════

def q3_settlement_direction(chart: dict) -> dict:
    """Compute weighted direction of settlement.

    Returns: {primary, secondary, all_scores, native_note, confidence}
    """
    lagna = chart.get('lagna', '')
    planets = chart.get('planets', {})
    karakas = _get_karakas(chart)

    scores = {d: 0 for d in set(PLANET_DIRECTION.values())}

    # Build planet → role → weight mapping
    lagna_lord = _get_house_lord(1, lagna)
    ak_planet = _get_karaka_planet(chart, 'atmakaraka')
    if not ak_planet:
        ak = chart.get('atmakaraka', {})
        ak_planet = ak.get('planet', '')
    dk_planet = _get_karaka_planet(chart, 'darakaraka')
    h4_lord = _get_house_lord(4, lagna)
    amk_planet = _get_karaka_planet(chart, 'amatyakaraka')

    planet_roles = {}
    if lagna_lord and lagna_lord in PLANET_DIRECTION:
        planet_roles[lagna_lord] = planet_roles.get(lagna_lord, 0) + 3
    if ak_planet and ak_planet in PLANET_DIRECTION:
        planet_roles[ak_planet] = planet_roles.get(ak_planet, 0) + 3
    if dk_planet and dk_planet in PLANET_DIRECTION:
        planet_roles[dk_planet] = planet_roles.get(dk_planet, 0) + 2
    if h4_lord and h4_lord in PLANET_DIRECTION:
        planet_roles[h4_lord] = planet_roles.get(h4_lord, 0) + 2
    if amk_planet and amk_planet in PLANET_DIRECTION:
        planet_roles[amk_planet] = planet_roles.get(amk_planet, 0) + 2
    # Moon always contributes
    planet_roles['Moon'] = planet_roles.get('Moon', 0) + 1

    for planet, wt in planet_roles.items():
        direction = PLANET_DIRECTION.get(planet, '')
        if direction:
            scores[direction] += wt

    # D9 bonuses
    nav_positions = chart.get('navamsa', {}).get('positions', {})
    for planet, nav in nav_positions.items():
        if not isinstance(nav, dict) or planet not in PLANET_DIRECTION:
            continue
        bonus = 0
        if nav.get('d9_dignity', '') in ['exalted', 'own']:
            bonus += 1
        if nav.get('is_vargottama', False):
            bonus += 1
        if nav.get('is_pushkara', False):
            bonus += 1
        if bonus:
            scores[PLANET_DIRECTION[planet]] += bonus

    ranked = sorted(scores.items(), key=lambda x: -x[1])

    # H4 permanence note
    sav = _get_sav(chart)
    h4_bav = _safe_int(sav.get('4', 0))
    perm_note = "strong home permanence wherever settled" if h4_bav >= 30 else "weaker home permanence"

    # Region mapping
    DIRECTION_REGIONS = {
        'East': 'Japan, Korea, Southeast Asia, Eastern India',
        'West': 'Europe, Americas, Western India',
        'North': 'Northern Europe, Russia, Canada, Northern India',
        'South': 'Africa, Southern India, Australia, Latin America',
        'Northeast': 'Northeast Asia, Nepal, Bhutan, Northeast India',
        'Northwest': 'UK, Scandinavia, Northwest India',
        'Southeast': 'Southeast Asia, Indonesia, Malaysia',
        'Southwest': 'Middle East, Gulf countries, Southwest India',
    }

    primary = ranked[0] if ranked else ('', 0)
    secondary = ranked[1] if len(ranked) > 1 else ('', 0)

    return {
        'primary': {'direction': primary[0], 'score': primary[1],
                     'regions': DIRECTION_REGIONS.get(primary[0], '')},
        'secondary': {'direction': secondary[0], 'score': secondary[1],
                       'regions': DIRECTION_REGIONS.get(secondary[0], '')},
        'all_scores': ranked,
        'native_note': f'H4 BAV={h4_bav} — {perm_note}',
        'confidence': 'HIGH' if primary[1] >= 8 else 'MODERATE' if primary[1] >= 5 else 'LOW',
    }


# ══════════════════════════════════════════════════════════════════════════════
# Q4: CHILDREN — Count, Gender, Issues, Timing
# ══════════════════════════════════════════════════════════════════════════════

def q4_children_analysis(chart: dict) -> dict:
    """Analyze children indicators: count, gender, issues, timing windows.

    Returns: {count, gender_tendency, issues, rescues, timing_windows, confidence}
    """
    lagna = chart.get('lagna', '')
    planets = chart.get('planets', {})
    sav = _get_sav(chart)

    H5_lord = _get_house_lord(5, lagna)
    H5_lord_house = _get_planet_house(chart, H5_lord)
    H5_occ = _get_house_occupants(chart, 5)
    H5_bav = _safe_int(sav.get('5', 0))

    PuK = _get_karaka_planet(chart, 'putrakaraka')
    PuK_house = _get_planet_house(chart, PuK) if PuK else 0
    PuK_nav = _get_navamsa(chart, PuK) if PuK else {}
    Jup_nav = _get_navamsa(chart, 'Jupiter')

    # Determine H5 sign
    lagna_idx = SIGNS.index(lagna) if lagna in SIGNS else 0
    h5_sign = SIGNS[(lagna_idx + 4) % 12]

    # ── Count ──
    base = sum(PLANET_CHILDREN_COUNT.get(p, 0) for p in H5_occ)
    if not H5_occ:
        base = PLANET_CHILDREN_COUNT.get(H5_lord, 1)

    mod = H5_POSITION_MOD.get(H5_lord_house, 0)
    jup_bonus = 1 if Jup_nav.get('d9_dignity', '') in ['exalted', 'own'] else 0
    puk_bonus = (1 if PuK_nav.get('is_vargottama', False) else 0) + \
                (1 if PuK_nav.get('is_pushkara', False) else 0)

    raw = base + mod + jup_bonus + puk_bonus
    realistic_low = max(0, raw - 1)
    realistic_high = min(raw + 1, 5)

    # ── Gender tendency ──
    g_score = 1 if SIGN_GENDER.get(h5_sign, '') == 'male' else -1
    for p in H5_occ:
        g = PLANET_GENDER.get(p, 'neutral')
        g_score += 1 if g == 'male' else (-1 if g == 'female' else 0)
    g = PLANET_GENDER.get(H5_lord, 'neutral')
    g_score += 1 if g == 'male' else (-1 if g == 'female' else 0)
    if PuK:
        g = PLANET_GENDER.get(PuK, 'neutral')
        g_score += 1 if g == 'male' else (-1 if g == 'female' else 0)

    if g_score >= 2:
        gender = 'Male tendency (first child likely male)'
    elif g_score <= -2:
        gender = 'Female tendency (first child likely female)'
    else:
        gender = 'Neutral / mixed (either possible)'

    # ── Issues & Rescues ──
    issues = []
    rescues = []

    # Shadbala check for H5 lord
    shadbala = chart.get('shadbala', {})
    h5_lord_sb = shadbala.get(H5_lord, shadbala.get('planets', {}).get(H5_lord, {}))
    h5_lord_cat = ''
    if isinstance(h5_lord_sb, dict):
        h5_lord_cat = h5_lord_sb.get('strength_category', '')

    if H5_lord_house in [6, 8, 12]:
        issues.append(f'DELAY: H5 lord {H5_lord} in dusthana H{H5_lord_house}')
    if h5_lord_cat == 'very_weak' and not (PuK_nav.get('is_vargottama') or
            PuK_nav.get('d9_dignity', '') in ['exalted', 'own']):
        issues.append(f'EFFORT: H5 lord {H5_lord} very weak Shadbala without D9 rescue')
    if PuK and PuK_house in [6, 8, 12]:
        issues.append(f'COMPLEXITY: Putrakaraka {PuK} in dusthana H{PuK_house}')
    if 'Rahu' in H5_occ:
        issues.append('INTENSITY: Rahu in H5 — unconventional or intense children experience')

    if PuK_nav.get('is_vargottama') or PuK_nav.get('is_pushkara'):
        rescues.append(f'RESCUE: PuK {PuK} Vargottama/Pushkara — guaranteed bond depth')
    if Jup_nav.get('d9_dignity', '') in ['exalted', 'own'] or Jup_nav.get('is_vargottama'):
        rescues.append('BLESSING: Jupiter D9 strong — children carry wisdom+fortune')
    if H5_bav >= 28:
        rescues.append(f'STRUCTURE: H5 BAV={H5_bav} — structural support for children')

    # ── Timing windows (7-layer, age-filtered) ──
    timing_windows = _find_dasha_timing_windows(chart, lagna, 'children')

    return {
        'count': {'raw': raw, 'range': f'{realistic_low}-{realistic_high}'},
        'gender_tendency': gender,
        'gender_score': g_score,
        'issues': issues,
        'rescues': rescues,
        'timing_windows': timing_windows,
        'H5_BAV': H5_bav,
        'H5_sign': h5_sign,
        'confidence': 'MODERATE',  # D7 gap reduces precision
        'note': 'D7 Saptamsa not available — treat as tendency not fact',
    }


def _find_children_timing(chart: dict, lagna: str, h5_lord: str, puk: str) -> list:
    """Find dasha windows with high children potential."""
    windows = []
    yks = _get_yogakarakas(chart)
    sav = _get_sav(chart)
    h5_bav_ok = _safe_int(sav.get('5', 0)) >= 26

    dt = chart.get('dasha_table', {})
    for maha in dt.get('mahadashas', []):
        md_lord = maha.get('lord', maha.get('planet', ''))
        for antar in maha.get('antardashas', []):
            ad_lord = antar.get('lord', antar.get('planet', ''))
            checks = {
                'PuK_active': puk in [md_lord, ad_lord],
                'Jupiter_active': 'Jupiter' in [md_lord, ad_lord],
                'H5_lord_active': h5_lord in [md_lord, ad_lord],
                'YK_active': any(yk in [ad_lord] for yk in yks) if yks else False,
                'H5_BAV_ok': h5_bav_ok,
            }
            score = sum(checks.values())
            if score >= 3:
                windows.append({
                    'md': md_lord, 'ad': ad_lord,
                    'start': antar.get('start_date', ''),
                    'end': antar.get('end_date', ''),
                    'score': score,
                    'level': 'STRONG' if score >= 4 else 'Moderate',
                    'conditions': [k for k, v in checks.items() if v],
                })

    return sorted(windows, key=lambda w: -w['score'])[:5]


# ══════════════════════════════════════════════════════════════════════════════
# Q5: PARTNER PROFILE
# ══════════════════════════════════════════════════════════════════════════════

def q5_partner_profile(chart: dict, gender: str = None) -> dict:
    """Analyze partner characteristics, financial impact, origin.

    Returns: {character, financial_impact, origin, post_marriage_settlement,
              spouse_karaka, name_syllable, confidence}
    """
    lagna = chart.get('lagna', '')
    karakas = _get_karakas(chart)

    # DK (Darakaraka) — spouse significator
    dk_data = karakas.get('darakaraka', {})
    dk_planet = dk_data.get('planet', '') if isinstance(dk_data, dict) else ''
    dk_house = _get_planet_house(chart, dk_planet) if dk_planet else 0
    dk_nak = dk_data.get('nakshatra', '') if isinstance(dk_data, dict) else ''

    # Spouse karaka based on gender
    if gender == 'male':
        spouse_karaka = 'Venus'
        spouse_karaka_label = 'Venus (wife karaka for male)'
    elif gender == 'female':
        spouse_karaka = 'Jupiter'
        spouse_karaka_label = 'Jupiter (husband karaka for female)'
    else:
        spouse_karaka = dk_planet or 'Venus'
        spouse_karaka_label = f'{spouse_karaka} (Darakaraka)'

    sk_nav = _get_navamsa(chart, spouse_karaka)
    sk_house = _get_planet_house(chart, spouse_karaka)

    # UPL (Upapada Lagna)
    special = chart.get('special_lagnas', {})
    upl = special.get('upapada_lagna', {})
    upl_lord = upl.get('lord', '')
    upl_house = _safe_int(upl.get('house', 0))
    spouse_q = upl.get('spouse_qualities', {})

    # ── Character + Appearance (Gap #16) ──
    character = {}
    if isinstance(dk_data, dict):
        sq = dk_data.get('spouse_qualities', {})
        character['nature'] = sq.get('nature', spouse_q.get('nature', 'unknown'))
        character['appearance'] = sq.get('appearance', spouse_q.get('appearance', ''))
    character['profession_hint'] = spouse_q.get('profession_hint', '')
    # Nakshatra-based profession (Gap #17)
    character['nakshatra_profession'] = NAKSHATRA_PROFESSIONS.get(dk_nak, '')
    # DK convergence with UPL lord — rare, very high confidence
    character['dk_upl_convergence'] = (dk_planet == upl_lord) if dk_planet and upl_lord else False

    # ── Financial impact ──
    sav = _get_sav(chart)
    H7_bav = _safe_int(sav.get('7', 0))
    H8_bav = _safe_int(sav.get('8', 0))

    fin_score = 0
    fin_notes = []

    DK_H_MAP = {11: 3, 2: 2, 9: 1, 5: 1, 8: 0, 10: 0, 7: 0, 6: -1, 12: -1, 3: -1}
    dkh = DK_H_MAP.get(dk_house, 0)
    fin_score += dkh
    if dk_planet:
        fin_notes.append(f'DK {dk_planet} in H{dk_house}: {dkh:+d}')

    if H7_bav >= 30:
        fin_score += 2; fin_notes.append(f'H7={H7_bav} excellent +2')
    elif H7_bav >= 25:
        fin_score += 1; fin_notes.append(f'H7={H7_bav} good +1')

    if H8_bav >= 30:
        fin_score += 2; fin_notes.append(f'H8={H8_bav} excellent joint finances +2')
    elif H8_bav >= 25:
        fin_score += 1; fin_notes.append(f'H8={H8_bav} ok +1')

    upl_lord_house = _get_planet_house(chart, upl_lord) if upl_lord else 0
    if upl_lord_house in [2, 11, 9, 5]:
        fin_score += 1; fin_notes.append(f'UPL lord in H{upl_lord_house} +1')

    if dk_nak in WEALTH_NAKSHATRAS:
        fin_score += 1; fin_notes.append(f'{dk_nak} wealth nakshatra +1')

    if fin_score >= 7:
        fin_verdict = "Partner SIGNIFICANTLY enhances finances"
    elif fin_score >= 5:
        fin_verdict = "Partner brings good financial compatibility"
    elif fin_score >= 3:
        fin_verdict = "Financially compatible — stable"
    elif fin_score >= 1:
        fin_verdict = "Moderate — functional financial contribution"
    else:
        fin_verdict = "Financial challenges possible — conscious management needed"

    # ── Foreign vs local partner ──
    foreign_score = 0
    if upl_house in [9, 12]:
        foreign_score += 2
    if dk_house in [9, 12]:
        foreign_score += 2
    h12_bav = _safe_int(sav.get('12', 0))
    if h12_bav >= 30:
        foreign_score += 1

    if foreign_score >= 4:
        origin = "Partner likely from foreign background/country"
    elif foreign_score >= 2:
        origin = "Some foreign connection — may have lived abroad"
    else:
        origin = "Partner likely local/same cultural background"

    # ── Post-marriage settlement ──
    settle_map = {
        4: "Home/property-based settlement (domestic)",
        9: "Overseas-dharma settlement — moves abroad",
        12: "Foreign settlement after marriage",
        10: "Career-directed settlement",
        7: "Partner's location determines home",
    }
    upl_12_lord_h = None
    if upl_lord:
        # 12th from UPL
        upl_12_sign_idx = (SIGNS.index(upl.get('sign', lagna)) + 11) % 12 if upl.get('sign') in SIGNS else 0
        upl_12_lord = SIGN_LORDS.get(SIGNS[upl_12_sign_idx], '')
        upl_12_lord_h = _get_planet_house(chart, upl_12_lord) if upl_12_lord else None

    post_settle = settle_map.get(upl_12_lord_h, f"Settlement context H{upl_12_lord_h}" if upl_12_lord_h else "Unclear")

    # ── Name syllable from DK nakshatra + pada ──
    name_syllable = _get_name_syllable(dk_nak, dk_data.get('pada', 1) if isinstance(dk_data, dict) else 1)

    return {
        'spouse_karaka': spouse_karaka_label,
        'spouse_karaka_d9': {
            'planet': spouse_karaka,
            'house': sk_house,
            'd9_dignity': sk_nav.get('d9_dignity', ''),
            'is_vargottama': sk_nav.get('is_vargottama', False),
            'is_pushkara': sk_nav.get('is_pushkara', False),
        },
        'character': character,
        'name_syllable': name_syllable,
        'financial_impact': {'score': fin_score, 'verdict': fin_verdict, 'notes': fin_notes},
        'partner_origin': origin,
        'post_marriage_settlement': post_settle,
        'H7_BAV': H7_bav,
        'H8_BAV': H8_bav,
        'confidence': 'HIGH' if dk_planet == upl_lord else 'MODERATE',
    }


NAKSHATRA_SYLLABLES = {
    'Ashwini': ['Chu', 'Che', 'Cho', 'La'],
    'Bharani': ['Li', 'Lu', 'Le', 'Lo'],
    'Krittika': ['A', 'I', 'U', 'E'],
    'Rohini': ['O', 'Va', 'Vi', 'Vu'],
    'Mrigashira': ['Ve', 'Vo', 'Ka', 'Ki'],
    'Ardra': ['Ku', 'Gha', 'Ing', 'Jha'],
    'Punarvasu': ['Ke', 'Ko', 'Ha', 'Hi'],
    'Pushya': ['Hu', 'He', 'Ho', 'Da'],
    'Ashlesha': ['Di', 'Du', 'De', 'Do'],
    'Magha': ['Ma', 'Mi', 'Mu', 'Me'],
    'Purva Phalguni': ['Mo', 'Ta', 'Ti', 'Tu'],
    'Uttara Phalguni': ['Te', 'To', 'Pa', 'Pi'],
    'Hasta': ['Pu', 'Sha', 'Na', 'Tha'],
    'Chitra': ['Pe', 'Po', 'Ra', 'Ri'],
    'Swati': ['Ru', 'Re', 'Ro', 'Ta'],
    'Vishakha': ['Ti', 'Tu', 'Te', 'To'],
    'Anuradha': ['Na', 'Ni', 'Nu', 'Ne'],
    'Jyeshtha': ['No', 'Ya', 'Yi', 'Yu'],
    'Mula': ['Ye', 'Yo', 'Ba', 'Bi'],
    'Purva Ashadha': ['Bu', 'Dha', 'Pha', 'Da'],
    'Uttara Ashadha': ['Be', 'Bo', 'Ja', 'Ji'],
    'Shravana': ['Ju', 'Je', 'Jo', 'Gha'],
    'Dhanishtha': ['Ga', 'Gi', 'Gu', 'Ge'],
    'Shatabhisha': ['Go', 'Sa', 'Si', 'Su'],
    'Purva Bhadrapada': ['Se', 'So', 'Da', 'Di'],
    'Uttara Bhadrapada': ['Du', 'Tha', 'Jha', 'Da'],
    'Revati': ['De', 'Do', 'Cha', 'Chi'],
}


def _get_name_syllable(nakshatra: str, pada: int) -> dict:
    """Get the predicted first syllable of spouse name from DK nakshatra+pada."""
    if not nakshatra:
        return {'syllable': '', 'nakshatra': '', 'pada': 0}

    # Handle alternate nakshatra names
    nak_map = {
        'P.Phalguni': 'Purva Phalguni', 'U.Phalguni': 'Uttara Phalguni',
        'P.Ashadha': 'Purva Ashadha', 'U.Ashadha': 'Uttara Ashadha',
        'P.Bhadrapada': 'Purva Bhadrapada', 'U.Bhadrapada': 'Uttara Bhadrapada',
        'P.Bhadra': 'Purva Bhadrapada', 'U.Bhadra': 'Uttara Bhadrapada',
    }
    nak = nak_map.get(nakshatra, nakshatra)

    syllables = NAKSHATRA_SYLLABLES.get(nak, [])
    pada_idx = max(0, min(int(pada) - 1, 3)) if pada else 0
    syllable = syllables[pada_idx] if pada_idx < len(syllables) else ''

    return {'syllable': syllable, 'nakshatra': nak, 'pada': pada}


# ══════════════════════════════════════════════════════════════════════════════
# Q6-Q17: EXPANDED PROFILING QUESTIONS (from BTRarch.md + v2 framework)
# ══════════════════════════════════════════════════════════════════════════════

def _find_dasha_timing_windows(chart: dict, lagna: str, domain: str,
                                max_windows: int = 5, min_age: float = 0,
                                max_future_years: int = 15) -> list:
    """7-layer dasha timing engine — scores EVERY AD period for a life domain.

    Instead of keyword matching, applies the full rate_dasha_period_7layer()
    to every antardasha and ranks them. Then filters by life-stage relevance.

    Minimum ages per domain (can't buy property at age 2):
        career=18, marriage=18, children=20, foreign=16, property=22,
        health=10, relocation=16, financial=18, spiritual=14

    Returns: [{md, ad, start, end, stars, star_display, score, era, start_age, end_age, factors}]
    """
    dt = chart.get('dasha_table', {})
    today = date.today().isoformat()
    current_age = dt.get('current_age', 30)
    max_future_age = current_age + max_future_years

    # Domain-specific minimum ages
    DOMAIN_MIN_AGE = {
        'career': 18, 'marriage': 18, 'children': 20, 'foreign': 16,
        'health': 10, 'property': 22, 'relocation': 16, 'financial': 18,
        'wealth': 18, 'spiritual': 14, 'education': 5, 'parents': 5,
        'general': 0,
    }
    effective_min_age = max(min_age, DOMAIN_MIN_AGE.get(domain, 0))

    windows = []

    for maha in dt.get('mahadashas', []):
        md = maha.get('lord', maha.get('planet', ''))
        for antar in maha.get('antardashas', []):
            ad = antar.get('lord', antar.get('planet', ''))
            start = antar.get('start_date', '')
            end = antar.get('end_date', '')
            start_age = antar.get('start_age', 0)
            end_age = antar.get('end_age', 0)

            if not md or not ad or not start:
                continue

            # Life-stage filter: skip periods before the person could experience this event
            if end_age < effective_min_age:
                continue
            # Skip periods too far in the future
            if start_age > max_future_age:
                continue

            # Apply FULL 7-layer scoring for this domain
            rating = rate_dasha_period_7layer(chart, md, ad, domain)

            # Only keep periods with meaningful score (stars >= 3 = interesting)
            if rating['stars'] < 3:
                continue

            # Tag era
            is_current = antar.get('is_current', False)
            if is_current:
                era = 'CURRENT'
            elif end <= today:
                era = 'PAST'
            else:
                era = 'FUTURE'

            windows.append({
                'md': md, 'ad': ad,
                'start': start, 'end': end,
                'stars': rating['stars'],
                'star_display': rating['star_display'],
                'score': rating['stars'],  # For backward compat
                'delivery_pct': rating['delivery_pct'],
                'era': era,
                'is_current': is_current,
                'start_age': round(start_age, 1),
                'end_age': round(end_age, 1),
                'why': ', '.join(rating['factors'][:3]),
                'factors': rating['factors'][:4],
            })

    # Sort: PAST first (for validation), then CURRENT, then FUTURE. Within each era, by stars desc
    era_order = {'PAST': 0, 'CURRENT': 1, 'FUTURE': 2}
    windows.sort(key=lambda w: (era_order.get(w['era'], 3), -w['stars'], -w.get('delivery_pct', 0)))

    return windows[:max_windows]


def q6_health_analysis(chart: dict) -> dict:
    """D6 Shashthamsa — health vulnerability, injury timing, chronic conditions."""
    lagna = chart.get('lagna', '')
    sav = _get_sav(chart)
    H6_bav = _safe_int(sav.get('6', 0))
    H8_bav = _safe_int(sav.get('8', 0))
    H1_bav = _safe_int(sav.get('1', 0))

    H6_lord = _get_house_lord(6, lagna)
    H8_lord = _get_house_lord(8, lagna)
    lagna_lord = _get_house_lord(1, lagna)
    H6_lord_house = _get_planet_house(chart, H6_lord)
    H8_lord_house = _get_planet_house(chart, H8_lord)
    lagna_lord_house = _get_planet_house(chart, lagna_lord)

    issues = []
    strengths = []

    # Lagna lord strength = vitality
    if H1_bav >= 30:
        strengths.append(f'H1 BAV={H1_bav} — strong vitality')
    elif H1_bav <= 22:
        issues.append(f'H1 BAV={H1_bav} — low vitality, health needs attention')

    # H6 = diseases/immunity
    if H6_bav >= 30:
        strengths.append(f'H6 BAV={H6_bav} — strong immunity, can overcome illness')
    if H6_lord_house in [1, 4, 7, 10]:
        issues.append(f'H6 lord {H6_lord} in kendra H{H6_lord_house} — disease prominence')

    # H8 = chronic, surgery
    if H8_bav >= 30:
        issues.append(f'H8 BAV={H8_bav} — intensity in 8th matters (surgery/transformation)')
    if H8_lord_house == 1:
        issues.append(f'H8 lord {H8_lord} in lagna — health vulnerability, surgery potential')

    # Mrityu bhaga check
    nav = chart.get('navamsa', {}).get('positions', {})
    for planet in ['Sun', 'Moon', 'Mars', 'Lagna']:
        p_nav = nav.get(planet, {})
        if p_nav.get('is_mrityu_bhaga'):
            issues.append(f'{planet} in Mrityu Bhaga — hidden health danger')

    # Mars/Saturn involvement (injury planets)
    mars_house = _get_planet_house(chart, 'Mars')
    saturn_house = _get_planet_house(chart, 'Saturn')
    if mars_house in [1, 6, 8]:
        issues.append(f'Mars in H{mars_house} — injury/surgery prone')
    if saturn_house in [1, 6, 8]:
        issues.append(f'Saturn in H{saturn_house} — chronic conditions, bone/joint')

    # Timing: when health events are most likely (Mars/Saturn/H6 lord active)
    timing = _find_dasha_timing_windows(chart, lagna, 'health')

    return {
        'issues': issues, 'strengths': strengths,
        'timing_windows': timing,
        'H1_BAV': H1_bav, 'H6_BAV': H6_bav, 'H8_BAV': H8_bav,
        'vulnerability': 'HIGH' if len(issues) >= 3 else 'MODERATE' if issues else 'LOW',
        'confidence': 'MODERATE',
    }


def q7_education_analysis(chart: dict) -> dict:
    """D24 Chaturvimshamsha — education, field of study, academic breaks."""
    lagna = chart.get('lagna', '')
    sav = _get_sav(chart)
    H4_bav = _safe_int(sav.get('4', 0))  # Education house
    H5_bav = _safe_int(sav.get('5', 0))  # Intelligence
    H9_bav = _safe_int(sav.get('9', 0))  # Higher education

    H4_lord = _get_house_lord(4, lagna)
    H5_lord = _get_house_lord(5, lagna)
    H9_lord = _get_house_lord(9, lagna)

    mercury_house = _get_planet_house(chart, 'Mercury')
    jupiter_house = _get_planet_house(chart, 'Jupiter')

    indicators = []

    # Mercury = intellect, Jupiter = wisdom/higher ed
    if mercury_house in [1, 4, 5, 9, 10]:
        indicators.append(f'Mercury in H{mercury_house} — strong intellect')
    if jupiter_house in [1, 4, 5, 9]:
        indicators.append(f'Jupiter in H{jupiter_house} — higher education supported')

    # H5 = intelligence, learning ability
    if H5_bav >= 28:
        indicators.append(f'H5 BAV={H5_bav} — excellent learning capacity')
    elif H5_bav <= 22:
        indicators.append(f'H5 BAV={H5_bav} — learning challenges, unconventional path')

    # H9 = higher education, foreign study
    if H9_bav >= 30:
        indicators.append(f'H9 BAV={H9_bav} — advanced degrees, possible foreign study')

    # Education disruption indicators
    disruptions = []
    h4_lord_house = _get_planet_house(chart, H4_lord)
    if h4_lord_house in [6, 8, 12]:
        disruptions.append(f'H4 lord in dusthana H{h4_lord_house} — education disruption likely')
    rahu_house = _get_planet_house(chart, 'Rahu')
    if rahu_house == 4:
        disruptions.append('Rahu in H4 — unconventional education, foreign university')

    return {
        'indicators': indicators, 'disruptions': disruptions,
        'H4_BAV': H4_bav, 'H5_BAV': H5_bav, 'H9_BAV': H9_bav,
        'education_strength': 'STRONG' if H5_bav >= 28 and H9_bav >= 28 else 'MODERATE' if H5_bav >= 24 else 'WEAK',
        'confidence': 'MODERATE',
    }


def q8_parent_events(chart: dict) -> dict:
    """D12 Dwadashamsa — parent karma, father/mother major life events."""
    lagna = chart.get('lagna', '')
    sav = _get_sav(chart)

    # H9 = father, H4 = mother
    H9_bav = _safe_int(sav.get('9', 0))
    H4_bav = _safe_int(sav.get('4', 0))

    sun_house = _get_planet_house(chart, 'Sun')    # Father karaka
    moon_house = _get_planet_house(chart, 'Moon')   # Mother karaka

    father_indicators = []
    mother_indicators = []

    # Sun placement = father's condition
    if sun_house in [6, 8, 12]:
        father_indicators.append(f'Sun in H{sun_house} — father challenges/distance')
    elif sun_house in [1, 9, 10]:
        father_indicators.append(f'Sun in H{sun_house} — father influential/supportive')

    # Moon placement = mother's condition
    if moon_house in [6, 8, 12]:
        mother_indicators.append(f'Moon in H{moon_house} — mother health/emotional challenges')
    elif moon_house in [1, 4, 7]:
        mother_indicators.append(f'Moon in H{moon_house} — mother nurturing/present')

    # H9/H4 BAV
    if H9_bav <= 22:
        father_indicators.append(f'H9 BAV={H9_bav} weak — father struggles')
    if H4_bav <= 22:
        mother_indicators.append(f'H4 BAV={H4_bav} weak — mother struggles')

    return {
        'father': father_indicators, 'mother': mother_indicators,
        'H9_BAV': H9_bav, 'H4_BAV': H4_bav,
        'confidence': 'MODERATE',
    }


def q9_property_analysis(chart: dict) -> dict:
    """D4 Chaturthamsa — property, vehicles, fixed assets."""
    lagna = chart.get('lagna', '')
    sav = _get_sav(chart)
    H4_bav = _safe_int(sav.get('4', 0))

    H4_lord = _get_house_lord(4, lagna)
    h4_lord_house = _get_planet_house(chart, H4_lord)
    mars_house = _get_planet_house(chart, 'Mars')  # Property karaka
    venus_house = _get_planet_house(chart, 'Venus')  # Luxury/vehicle karaka

    indicators = []

    if H4_bav >= 30:
        indicators.append(f'H4 BAV={H4_bav} — strong property ownership')
    elif H4_bav <= 22:
        indicators.append(f'H4 BAV={H4_bav} — property challenges, may rent long-term')

    if mars_house == 4:
        indicators.append('Mars in H4 — land/property acquisition')
    if venus_house == 4:
        indicators.append('Venus in H4 — luxury home, vehicles')

    if h4_lord_house in [11, 2]:
        indicators.append(f'H4 lord in H{h4_lord_house} — property brings wealth')
    elif h4_lord_house in [6, 8, 12]:
        indicators.append(f'H4 lord in H{h4_lord_house} — property disputes/losses')

    timing = _find_dasha_timing_windows(chart, lagna, 'property')

    return {
        'indicators': indicators,
        'timing_windows': timing,
        'H4_BAV': H4_bav,
        'property_strength': classify_bav(H4_bav)['level'],
        'confidence': 'MODERATE',
    }


def q10_marriage_timing(chart: dict) -> dict:
    """D9 Navamsa — marriage timing windows from dasha analysis."""
    lagna = chart.get('lagna', '')
    sav = _get_sav(chart)
    H7_bav = _safe_int(sav.get('7', 0))

    H7_lord = _get_house_lord(7, lagna)
    venus_house = _get_planet_house(chart, 'Venus')
    dk_planet = _get_karaka_planet(chart, 'darakaraka')
    yks = _get_yogakarakas(chart)

    # Find marriage timing windows
    windows = []
    dt = chart.get('dasha_table', {})
    for maha in dt.get('mahadashas', []):
        md = maha.get('lord', maha.get('planet', ''))
        for antar in maha.get('antardashas', []):
            ad = antar.get('lord', antar.get('planet', ''))
            checks = {
                'H7_lord': H7_lord in [md, ad],
                'Venus': 'Venus' in [md, ad],
                'DK': dk_planet in [md, ad] if dk_planet else False,
                'YK': any(yk in [ad] for yk in yks) if yks else False,
            }
            score = sum(checks.values())
            if score >= 2:
                windows.append({
                    'md': md, 'ad': ad,
                    'start': antar.get('start_date', ''),
                    'end': antar.get('end_date', ''),
                    'score': score,
                    'level': 'STRONG' if score >= 3 else 'Moderate',
                })

    # 7-layer timing windows (age-filtered, past + future)
    timing_windows = _find_dasha_timing_windows(chart, lagna, 'marriage')

    return {
        'windows': sorted(windows, key=lambda w: -w['score'])[:5],
        'timing_windows': timing_windows,
        'H7_BAV': H7_bav,
        'H7_strength': classify_bav(H7_bav)['level'],
        'confidence': 'MODERATE',
    }


def q11_relocation_analysis(chart: dict) -> dict:
    """D4 — relocation indicators, direction, timing."""
    lagna = chart.get('lagna', '')
    sav = _get_sav(chart)
    H4_bav = _safe_int(sav.get('4', 0))
    H12_bav = _safe_int(sav.get('12', 0))

    H4_lord = _get_house_lord(4, lagna)
    h4_lord_house = _get_planet_house(chart, H4_lord)
    rahu_house = _get_planet_house(chart, 'Rahu')

    indicators = []
    if h4_lord_house in [3, 9, 12]:
        indicators.append(f'H4 lord in H{h4_lord_house} — relocation from birthplace')
    if rahu_house in [4, 7, 9, 12]:
        indicators.append(f'Rahu in H{rahu_house} — foreign/distant relocation')
    if H12_bav >= 28:
        indicators.append(f'H12 BAV={H12_bav} — overseas channel strong')

    timing = _find_dasha_timing_windows(chart, lagna, 'foreign')

    return {
        'indicators': indicators,
        'timing_windows': timing,
        'relocation_likely': len(indicators) >= 2,
        'H4_BAV': H4_bav, 'H12_BAV': H12_bav,
        'confidence': 'MODERATE',
    }


def q12_personality_type(chart: dict) -> dict:
    """D1 — personality classification from lagna + Moon + dominant planets."""
    lagna = chart.get('lagna', '')
    moon_sign = chart.get('planets', {}).get('Moon', {}).get('sign', '')

    FIRE = {'Aries', 'Leo', 'Sagittarius'}
    EARTH = {'Taurus', 'Virgo', 'Capricorn'}
    AIR = {'Gemini', 'Libra', 'Aquarius'}
    WATER = {'Cancer', 'Scorpio', 'Pisces'}

    traits = []
    if lagna in FIRE:
        traits.append('leadership, ambitious, action-oriented')
    elif lagna in EARTH:
        traits.append('practical, material, methodical')
    elif lagna in AIR:
        traits.append('intellectual, communicative, analytical')
    elif lagna in WATER:
        traits.append('emotional, intuitive, nurturing')

    if moon_sign in FIRE:
        traits.append('emotionally passionate, independent')
    elif moon_sign in EARTH:
        traits.append('emotionally stable, security-focused')
    elif moon_sign in AIR:
        traits.append('mentally active, socially oriented')
    elif moon_sign in WATER:
        traits.append('deeply feeling, empathetic, mood-sensitive')

    return {
        'lagna_element': 'fire' if lagna in FIRE else 'earth' if lagna in EARTH else 'air' if lagna in AIR else 'water',
        'moon_element': 'fire' if moon_sign in FIRE else 'earth' if moon_sign in EARTH else 'air' if moon_sign in AIR else 'water',
        'traits': traits,
        'description': f'{lagna} lagna ({traits[0] if traits else "unknown"}) + {moon_sign} Moon ({traits[1] if len(traits) > 1 else ""})',
        'confidence': 'HIGH',
    }


def q13_financial_milestone(chart: dict) -> dict:
    """H2/H11 — wealth indicators, financial peaks and troughs."""
    lagna = chart.get('lagna', '')
    sav = _get_sav(chart)
    H2_bav = _safe_int(sav.get('2', 0))
    H11_bav = _safe_int(sav.get('11', 0))

    H2_lord = _get_house_lord(2, lagna)
    H11_lord = _get_house_lord(11, lagna)
    h2_lord_house = _get_planet_house(chart, H2_lord)
    h11_lord_house = _get_planet_house(chart, H11_lord)

    indicators = []
    if H11_bav >= 30:
        indicators.append(f'H11 BAV={H11_bav} — excellent gains, income growth')
    elif H11_bav <= 22:
        indicators.append(f'H11 BAV={H11_bav} — income challenges, slow gains')

    if H2_bav >= 30:
        indicators.append(f'H2 BAV={H2_bav} — strong savings, family wealth')

    if h11_lord_house in [1, 2, 5, 9, 10]:
        indicators.append(f'H11 lord in H{h11_lord_house} — wealth flows easily')
    elif h11_lord_house in [6, 8, 12]:
        indicators.append(f'H11 lord in H{h11_lord_house} — financial hurdles')

    timing = _find_dasha_timing_windows(chart, lagna, 'wealth')

    return {
        'indicators': indicators,
        'timing_windows': timing,
        'H2_BAV': H2_bav, 'H11_BAV': H11_bav,
        'wealth_strength': 'STRONG' if H11_bav >= 28 and H2_bav >= 26 else 'MODERATE' if H11_bav >= 24 else 'WEAK',
        'confidence': 'MODERATE',
    }


def q14_spiritual_crisis(chart: dict) -> dict:
    """H8/H12 — major life crises, spiritual awakening, transformation."""
    lagna = chart.get('lagna', '')
    sav = _get_sav(chart)
    H8_bav = _safe_int(sav.get('8', 0))
    H12_bav = _safe_int(sav.get('12', 0))

    ketu_house = _get_planet_house(chart, 'Ketu')
    saturn_house = _get_planet_house(chart, 'Saturn')
    H12_occ = _get_house_occupants(chart, 12)

    indicators = []
    if ketu_house in [1, 8, 12]:
        indicators.append(f'Ketu in H{ketu_house} — spiritual inclination, detachment')
    if saturn_house in [8, 12]:
        indicators.append(f'Saturn in H{saturn_house} — deep karmic lessons')
    if H8_bav >= 30:
        indicators.append(f'H8 BAV={H8_bav} — intense transformation periods')
    if H12_occ:
        indicators.append(f'H12 occupied by {",".join(H12_occ)} — overseas, isolation, or spiritual retreat')

    timing = _find_dasha_timing_windows(chart, lagna, 'spiritual')

    return {
        'indicators': indicators,
        'timing_windows': timing,
        'H8_BAV': H8_bav, 'H12_BAV': H12_bav,
        'transformation_intensity': 'HIGH' if len(indicators) >= 2 else 'MODERATE' if indicators else 'LOW',
        'confidence': 'MODERATE',
    }


# ══════════════════════════════════════════════════════════════════════════════
# DASHA-PERIOD VALIDATION GENERATOR (from v2 7-Layer Method)
# ══════════════════════════════════════════════════════════════════════════════

def generate_dasha_period_predictions(chart: dict) -> list:
    """Generate testable predictions for each AD period in the next 10 years.

    Each prediction = a verifiable claim the user can confirm/deny.
    Uses rate_dasha_period_7layer() for each period.
    """
    dt = chart.get('dasha_table', {})
    predictions = []

    DOMAIN_KEYWORDS = {
        'career': ['H10', '10th', 'AmK', 'Sun', 'career', 'promotion'],
        'marriage': ['H7', '7th', 'Venus', 'DK', 'marriage', 'relationship'],
        'children': ['H5', '5th', 'Jupiter', 'PuK', 'children'],
        'wealth': ['H2', 'H11', '2nd', '11th', 'wealth', 'income'],
        'health': ['H1', 'H6', 'H8', 'Mars', 'Saturn', 'health'],
        'foreign': ['H9', 'H12', 'Rahu', 'foreign', 'travel'],
    }

    for maha in dt.get('mahadashas', []):
        md = maha.get('lord', maha.get('planet', ''))
        for antar in maha.get('antardashas', []):
            ad = antar.get('lord', antar.get('planet', ''))
            start = antar.get('start_date', '')
            end = antar.get('end_date', '')

            if not md or not ad:
                continue

            # Rate this period across domains
            for domain in ['career', 'marriage', 'health', 'foreign']:
                rating = rate_dasha_period_7layer(chart, md, ad, domain)
                if rating['stars'] >= 4 or rating['stars'] <= 1:
                    # Strong prediction (high or low) — worth validating
                    predictions.append({
                        'md': md, 'ad': ad,
                        'start': start, 'end': end,
                        'domain': domain,
                        'stars': rating['stars'],
                        'star_display': rating['star_display'],
                        'prediction': f"{domain.title()}: {rating['language']}",
                        'delivery_pct': rating['delivery_pct'],
                        'factors': rating['factors'][:3],
                        'is_current': antar.get('is_current', False),
                    })

    return sorted(predictions, key=lambda p: (-p.get('is_current', False), -abs(p['stars'] - 3)))[:15]


# ══════════════════════════════════════════════════════════════════════════════
# UNIFIED ENGINE — Age-Aware + All 17 Questions
# ══════════════════════════════════════════════════════════════════════════════

class VedicResearchEngine:
    """Unified 5-question research engine with age/context awareness.

    Runs ALL 5 scoring algorithms, then filters by age relevance.
    Output feeds into: BTR pre-check, LLM prompt injection, chat insights.
    """

    def __init__(self, chart: dict, dob: str = None, gender: str = None):
        self.chart = chart
        self.dob = dob
        self.gender = gender
        self.age = self._compute_age()
        self.life_context = self._get_life_context()
        self.accuracy_weights = self._load_accuracy_weights()

    def _compute_age(self) -> int:
        if not self.dob:
            return 30
        try:
            birth = datetime.strptime(self.dob, "%Y-%m-%d").date()
            return (date.today() - birth).days // 365
        except Exception:
            return 30

    def _get_life_context(self):
        """Get life context if available."""
        try:
            from life_context_engine import LifeContextEngine
            engine = LifeContextEngine()
            return engine.get_life_context(dob=self.dob, name=None, gender=self.gender)
        except Exception:
            return None

    def _load_accuracy_weights(self) -> dict:
        """Load feedback-derived accuracy weights from disk.
        Reads BOTH domain-level AND per-rule weights (extended format from FeedbackAnalysisAgent).
        """
        self._rule_weights = {}
        try:
            # Try extended format first (from FeedbackAnalysisAgent)
            weights_path = Path(__file__).parent / "deep_matrix" / "models" / "rule_accuracy_weights.json"
            if weights_path.exists():
                data = json.loads(weights_path.read_text())
                self._rule_weights = data.get("rule_weights", {})
                return data.get("domain_accuracy", {})
            # Fallback: old format
            old_path = Path(__file__).parent / "deep_matrix" / "models" / "feedback_accuracy_weights.json"
            if old_path.exists():
                data = json.loads(old_path.read_text())
                return data.get("domain_accuracy", {})
        except Exception:
            pass
        return {}

    def _ensure_full_dasha_table(self):
        """Ensure chart has the full 120-year Vimshottari dasha table.

        The chart from /chart/compute only has active_dasha (current period).
        For timing predictions (past AND future), we need ALL MD/AD periods.
        Computes once using dasha_life_mapper and caches on self.chart.
        """
        dt = self.chart.get('dasha_table', {})
        if dt.get('mahadashas') and len(dt['mahadashas']) > 1:
            return  # Already has full table

        if not self.dob:
            return

        try:
            from dasha_life_mapper import get_dasha_life_mapper
            mapper = get_dasha_life_mapper(self.chart, self.dob)
            full_table = mapper.get_full_dasha_table()
            self.chart['dasha_table'] = full_table
            logger.debug(f"Enriched chart with full dasha table: {len(full_table.get('mahadashas', []))} MDs")
        except Exception as e:
            logger.warning(f"Failed to compute full dasha table: {e}")

    def analyze_all(self) -> dict:
        """Run all 14 questions + dasha predictions with full 120-year timing.

        Returns dict with:
          q1-q14, dasha_predictions,
          meta: {age, age_group, relevance_weights, verifiable_predictions}
        """
        # CRITICAL: Ensure we have the full 120-year dasha table for timing
        self._ensure_full_dasha_table()

        results = {}

        # Core 5 questions — always computed
        results['q1_foreign'] = q1_foreign_settlement(self.chart)
        results['q2_career'] = q2_career_promotion(self.chart)
        results['q3_direction'] = q3_settlement_direction(self.chart)
        results['q4_children'] = q4_children_analysis(self.chart)
        results['q5_partner'] = q5_partner_profile(self.chart, self.gender)

        # Expanded profiling questions (Q6-Q14) — from BTRarch.md + v2 framework
        results['q6_health'] = q6_health_analysis(self.chart)
        results['q7_education'] = q7_education_analysis(self.chart)
        results['q8_parents'] = q8_parent_events(self.chart)
        results['q9_property'] = q9_property_analysis(self.chart)
        results['q10_marriage_timing'] = q10_marriage_timing(self.chart)
        results['q11_relocation'] = q11_relocation_analysis(self.chart)
        results['q12_personality'] = q12_personality_type(self.chart)
        results['q13_financial'] = q13_financial_milestone(self.chart)
        results['q14_spiritual'] = q14_spiritual_crisis(self.chart)

        # Dasha-period predictions — testable claims for each AD period
        results['dasha_predictions'] = generate_dasha_period_predictions(self.chart)

        # Apply feedback-derived accuracy weights to confidence levels
        self._adjust_confidence_from_feedback(results)

        # Age-weighted relevance
        weights = self._compute_relevance_weights()
        results['meta'] = {
            'age': self.age,
            'age_group': self._age_group(),
            'gender': self.gender or 'unknown',
            'relevance_weights': weights,
            'verifiable_predictions': self._extract_verifiable(results, weights),
        }

        return results

    def _age_group(self) -> str:
        if self.age < 25:
            return 'youth'
        elif self.age < 35:
            return 'young_professional'
        else:
            return 'mature'

    def _adjust_confidence_from_feedback(self, results: dict):
        """Adjust confidence levels using feedback-derived accuracy weights.

        If our foreign settlement predictions historically have 85% accuracy,
        boost confidence. If children predictions only 40%, downgrade.
        This is THE learning loop — user feedback improves future predictions.
        """
        if not self.accuracy_weights:
            return

        DOMAIN_MAP = {
            'q1_foreign': 'foreign_settlement',
            'q2_career': 'career',
            'q3_direction': 'direction',
            'q4_children': 'children',
            'q5_partner': 'marriage',
        }

        for qkey, domain in DOMAIN_MAP.items():
            if qkey not in results:
                continue
            acc = self.accuracy_weights.get(domain)
            if acc is None:
                continue

            q = results[qkey]
            original = q.get('confidence', 'MODERATE')

            # Adjust: high accuracy (>0.7) → boost, low (<0.4) → downgrade
            if acc >= 0.75 and original != 'HIGH':
                q['confidence'] = 'HIGH'
                q['confidence_note'] = f'Boosted by {acc:.0%} historical accuracy'
            elif acc < 0.4 and original == 'HIGH':
                q['confidence'] = 'MODERATE'
                q['confidence_note'] = f'Downgraded: only {acc:.0%} historical accuracy'
            elif acc < 0.25:
                q['confidence'] = 'LOW'
                q['confidence_note'] = f'Low: {acc:.0%} historical accuracy — treat as tendency'

            q['feedback_accuracy'] = round(acc, 3)

        # Per-rule adjustments (from FeedbackAnalysisAgent extended format)
        if hasattr(self, '_rule_weights') and self._rule_weights:
            lagna = self.chart.get('lagna', '')
            for qkey in ['q1_foreign', 'q2_career', 'q3_direction', 'q4_children', 'q5_partner']:
                q = results.get(qkey, {})
                reasons = q.get('reasons', [])
                rule_hits = []
                for rk, rdata in self._rule_weights.items():
                    # Check if any reason text matches this rule key
                    for reason in reasons:
                        if rk.lower() in reason.lower() or any(w in reason.lower() for w in rk.lower().split('_') if len(w) > 3):
                            # Use lagna-specific accuracy if available
                            lagna_key = f"{lagna}_lagna"
                            lagna_acc = rdata.get("conditions", {}).get(lagna_key)
                            overall_acc = rdata.get("accuracy", 0.5)
                            rule_hits.append({
                                "rule": rk,
                                "accuracy": round(lagna_acc if lagna_acc is not None else overall_acc, 3),
                                "stars": rdata.get("reliability_stars", 3),
                                "lagna_specific": lagna_acc is not None,
                            })
                            break
                if rule_hits:
                    q['rule_level_accuracy'] = rule_hits
                    avg = sum(h["accuracy"] for h in rule_hits) / len(rule_hits)
                    q['avg_rule_accuracy'] = round(avg, 3)

    def _compute_relevance_weights(self) -> dict:
        """Age-aware relevance weights for each question.
        1.0 = highly relevant at this age, 0.3 = low relevance.
        """
        age = self.age
        weights = {}

        # Q1 Foreign: relevant at any age, peaks 22-40
        if 22 <= age <= 40:
            weights['q1_foreign'] = 1.0
        elif age < 22:
            weights['q1_foreign'] = 0.5  # Planning stage
        else:
            weights['q1_foreign'] = 0.7  # May have already happened

        # Q2 Career: relevant 20+, peaks 25-55
        if 25 <= age <= 55:
            weights['q2_career'] = 1.0
        elif age < 25:
            weights['q2_career'] = 0.6
        else:
            weights['q2_career'] = 0.5

        # Q3 Direction: always relevant
        weights['q3_direction'] = 0.9

        # Q4 Children: low for youth, peaks 25-45
        if 25 <= age <= 45:
            weights['q4_children'] = 1.0
        elif age < 25:
            weights['q4_children'] = 0.3  # Don't ask a 19-year-old
        else:
            weights['q4_children'] = 0.6  # May have already happened — still useful for BTR

        # Q5 Partner: relevant 18+, peaks 22-40
        if 22 <= age <= 40:
            weights['q5_partner'] = 1.0
        elif age < 22:
            weights['q5_partner'] = 0.5
        else:
            weights['q5_partner'] = 0.7

        # Q6 Health: always relevant, increases with age
        weights['q6_health'] = 0.6 if age < 30 else 0.8 if age < 50 else 1.0

        # Q7 Education: peaks 15-28
        weights['q7_education'] = 1.0 if 15 <= age <= 28 else 0.5 if age < 15 else 0.4

        # Q8 Parents: always relevant (everyone has parents)
        weights['q8_parents'] = 0.8 if age < 40 else 0.9

        # Q9 Property: relevant 28+
        weights['q9_property'] = 0.3 if age < 25 else 0.7 if age < 35 else 1.0

        # Q10 Marriage timing: peaks 20-40
        weights['q10_marriage_timing'] = 1.0 if 20 <= age <= 40 else 0.5

        # Q11 Relocation: relevant 18+
        weights['q11_relocation'] = 0.4 if age < 18 else 0.8

        # Q12 Personality: always relevant (instant validation)
        weights['q12_personality'] = 1.0

        # Q13 Financial: relevant 22+
        weights['q13_financial'] = 0.3 if age < 22 else 0.7 if age < 35 else 1.0

        # Q14 Spiritual: low for youth, peaks 35+
        weights['q14_spiritual'] = 0.2 if age < 25 else 0.5 if age < 35 else 0.8

        return weights

    def _extract_verifiable(self, results: dict, weights: dict) -> list:
        """Extract verifiable predictions sorted by relevance.
        These are concrete claims the user can confirm/deny.
        """
        preds = []

        # Q1: Foreign
        q1 = results['q1_foreign']
        if q1['score'] >= 4:
            preds.append({
                'question': 'Have you lived abroad for extended periods?',
                'prediction': q1['verdict'],
                'confidence': q1['confidence'],
                'relevance': weights.get('q1_foreign', 0.5),
                'source': 'q1_foreign',
            })

        # Q2: Career
        q2 = results['q2_career']
        if q2['current_period']['score'] >= 3:
            preds.append({
                'question': 'Are you currently experiencing career growth or promotion?',
                'prediction': q2['current_period']['level'],
                'confidence': q2['confidence'],
                'relevance': weights.get('q2_career', 0.5),
                'source': 'q2_career',
            })

        # Q3: Direction
        q3 = results['q3_direction']
        preds.append({
            'question': f'If you moved, was it towards the {q3["primary"]["direction"]}?',
            'prediction': f'{q3["primary"]["direction"]} ({q3["primary"]["regions"]})',
            'confidence': q3['confidence'],
            'relevance': weights.get('q3_direction', 0.5),
            'source': 'q3_direction',
        })

        # Q4: Children (only if age-relevant)
        q4 = results['q4_children']
        if weights.get('q4_children', 0) >= 0.6:
            preds.append({
                'question': 'How many children do you have? Gender of first child?',
                'prediction': f'{q4["count"]["range"]} children, {q4["gender_tendency"]}',
                'confidence': q4['confidence'],
                'relevance': weights.get('q4_children', 0.5),
                'source': 'q4_children',
            })

        # Q5: Partner
        q5 = results['q5_partner']
        if weights.get('q5_partner', 0) >= 0.5:
            preds.append({
                'question': 'Does your partner description match?',
                'prediction': f'Partner: {q5["character"].get("nature", "?")}. Financial: {q5["financial_impact"]["verdict"]}',
                'confidence': q5['confidence'],
                'relevance': weights.get('q5_partner', 0.5),
                'source': 'q5_partner',
            })

        # Q6: Health
        q6 = results.get('q6_health', {})
        if weights.get('q6_health', 0) >= 0.6 and q6.get('vulnerability') in ('HIGH', 'MODERATE'):
            preds.append({
                'question': 'Have you had major health events (surgery, injury, chronic condition)?',
                'prediction': f'Health vulnerability: {q6.get("vulnerability")}. {"; ".join(q6.get("issues", [])[:2])}',
                'confidence': q6.get('confidence', 'MODERATE'),
                'relevance': weights.get('q6_health', 0.5),
                'source': 'q6_health',
            })

        # Q7: Education
        q7 = results.get('q7_education', {})
        if weights.get('q7_education', 0) >= 0.5:
            preds.append({
                'question': 'Did you have any education disruptions or field changes?',
                'prediction': f'Education: {q7.get("education_strength", "?")}. {"; ".join(q7.get("disruptions", [])[:2])}' if q7.get('disruptions') else f'Education: {q7.get("education_strength", "MODERATE")}',
                'confidence': q7.get('confidence', 'MODERATE'),
                'relevance': weights.get('q7_education', 0.5),
                'source': 'q7_education',
            })

        # Q8: Parents
        q8 = results.get('q8_parents', {})
        if weights.get('q8_parents', 0) >= 0.7:
            father = q8.get('father', [])
            mother = q8.get('mother', [])
            if father or mother:
                preds.append({
                    'question': 'Did your parents experience major career shifts or health issues?',
                    'prediction': f'Father: {father[0] if father else "stable"}. Mother: {mother[0] if mother else "stable"}',
                    'confidence': q8.get('confidence', 'MODERATE'),
                    'relevance': weights.get('q8_parents', 0.5),
                    'source': 'q8_parents',
                })

        # Q9: Property
        q9 = results.get('q9_property', {})
        if weights.get('q9_property', 0) >= 0.6:
            preds.append({
                'question': 'Have you purchased a home or major property?',
                'prediction': f'Property: {q9.get("property_strength", "?")}. {"; ".join(q9.get("indicators", [])[:2])}',
                'confidence': q9.get('confidence', 'MODERATE'),
                'relevance': weights.get('q9_property', 0.5),
                'source': 'q9_property',
            })

        # Q12: Personality (always verifiable, instant)
        q12 = results.get('q12_personality', {})
        if q12.get('description'):
            preds.append({
                'question': 'Does this personality description match you?',
                'prediction': q12['description'],
                'confidence': q12.get('confidence', 'HIGH'),
                'relevance': weights.get('q12_personality', 1.0),
                'source': 'q12_personality',
            })

        # Q13: Financial
        q13 = results.get('q13_financial', {})
        if weights.get('q13_financial', 0) >= 0.6:
            preds.append({
                'question': 'Have you experienced significant financial gains or losses?',
                'prediction': f'Wealth: {q13.get("wealth_strength", "?")}. {"; ".join(q13.get("indicators", [])[:2])}',
                'confidence': q13.get('confidence', 'MODERATE'),
                'relevance': weights.get('q13_financial', 0.5),
                'source': 'q13_financial',
            })

        # Sort by relevance × confidence priority
        conf_order = {'HIGH': 3, 'MODERATE': 2, 'LOW': 1}
        preds.sort(key=lambda p: -(p['relevance'] * conf_order.get(p['confidence'], 1)))

        return preds

    def get_btr_precheck(self) -> dict:
        """Pre-check predictions for BTR — these validate chart accuracy
        BEFORE attempting time rectification.

        If user's answers diverge wildly from these predictions,
        the stated time may be significantly off.
        """
        results = self.analyze_all()
        preds = results['meta']['verifiable_predictions']

        # Select top 3 by relevance for BTR pre-check
        btr_preds = [p for p in preds if p['relevance'] >= 0.6][:3]

        return {
            'precheck_questions': btr_preds,
            'foreign_score': results['q1_foreign']['score'],
            'foreign_verdict': results['q1_foreign']['verdict'],
            'direction': results['q3_direction']['primary']['direction'],
            'children_tendency': results['q4_children']['gender_tendency'] if results['meta']['relevance_weights'].get('q4_children', 0) >= 0.6 else None,
        }

    def get_prompt_injection(self) -> str:
        """Generate a text block to inject into LLM prompts as ground truth.

        This replaces vague LLM speculation with computed certainties.
        """
        results = self.analyze_all()
        lines = ["## PRE-COMPUTED RESEARCH FINDINGS (ground truth — cite these in predictions)"]
        lines.append("## NARRATION RULES: 1) Always anchor to specific data (BAV score, house number). "
                      "2) Translate every technical term. 3) Separate structural vs timing predictions. "
                      "4) Cautions must be specific + actionable. 5) 5-star windows are rare — earn them.")

        # Current period 7-layer rating
        md, ad, _ = _get_dasha_lords(self.chart)
        if md and ad:
            rating = rate_dasha_period_7layer(self.chart, md, ad)
            lines.append(f"\n**Current Period Rating:** {rating['star_display']} ({rating['language']})")
            lines.append(f"  AD lord {ad}: delivery ~{rating['delivery_pct']}%")
            for f in rating['factors'][:5]:
                lines.append(f"  - {f}")

        # Q1
        q1 = results['q1_foreign']
        lines.append(f"\n**Foreign Settlement:** Score {q1['score']}/14 → {q1['verdict']} ({q1['confidence']})")
        for r in q1['reasons'][:5]:
            lines.append(f"  - {r}")
        if q1.get('citizenship_windows'):
            for w in q1['citizenship_windows'][:2]:
                lines.append(f"  - Citizenship {w['formula']}: {w['label']} ({w.get('start','')}-{w.get('end','')})")
        if q1.get('migration_timing'):
            for m in q1['migration_timing'][:2]:
                lines.append(f"  - Migration: {m['signal']} ({m['start']}-{m['end']})")

        # Q2
        q2 = results['q2_career']
        lines.append(f"\n**Career:** Ceiling: {q2['career_ceiling']}. Primary channel: {q2['primary_channel']}")
        lines.append(f"  Current period: {q2['current_period']['level']} (score {q2['current_period']['score']}/6)")
        if q2['career_domain']:
            lines.append(f"  Domain: {q2['career_domain']}")
        # BAV classification for career houses
        sav = _get_sav(self.chart)
        for h in [10, 9, 12]:
            bav_val = _safe_int(sav.get(str(h), 0))
            if bav_val:
                cl = classify_bav(bav_val)
                lines.append(f"  H{h} BAV={bav_val} ({cl['level']}): {cl['language']}")
        for w in q2['promotion_windows'][:3]:
            lines.append(f"  - Promotion window: {w['md']}-{w['ad']} ({w['start']}-{w['end']}) score {w['score']}/6 {w['level']}")

        # Q3
        q3 = results['q3_direction']
        lines.append(f"\n**Direction:** Primary: {q3['primary']['direction']} (score {q3['primary']['score']}, regions: {q3['primary']['regions']}). "
                      f"Secondary: {q3['secondary']['direction']} (score {q3['secondary']['score']})")
        lines.append(f"  {q3['native_note']}")

        # Q4
        q4 = results['q4_children']
        w = results['meta']['relevance_weights'].get('q4_children', 0)
        if w >= 0.5:
            h5_cl = classify_bav(q4['H5_BAV'])
            lines.append(f"\n**Children:** Count {q4['count']['range']}. {q4['gender_tendency']}. "
                          f"H5 BAV={q4['H5_BAV']} ({h5_cl['level']}: {h5_cl['language']})")
            for iss in q4['issues']:
                lines.append(f"  - {iss}")
            for res in q4['rescues']:
                lines.append(f"  - {res}")
            if q4['timing_windows']:
                best = q4['timing_windows'][0]
                lines.append(f"  - Best timing: {best['md']}-{best['ad']} ({best['start']}-{best['end']}) {best['level']}")

        # Q5
        q5 = results['q5_partner']
        lines.append(f"\n**Partner:** {q5['spouse_karaka']}. "
                      f"Nature: {q5['character'].get('nature', '?')}. "
                      f"Appearance: {q5['character'].get('appearance', 'N/A')}. "
                      f"Origin: {q5['partner_origin']}")
        lines.append(f"  Finance: {q5['financial_impact']['verdict']} (score {q5['financial_impact']['score']})")
        prof = q5['character'].get('nakshatra_profession', '') or q5['character'].get('profession_hint', '')
        if prof:
            lines.append(f"  Profession: {prof}")
        if q5['name_syllable'].get('syllable'):
            lines.append(f"  Name starts with: '{q5['name_syllable']['syllable']}' ({q5['name_syllable']['nakshatra']} pada {q5['name_syllable']['pada']})")
        lines.append(f"  Post-marriage: {q5['post_marriage_settlement']}")
        if q5['character'].get('dk_upl_convergence'):
            lines.append(f"  HIGH CONFIDENCE: DK = UPL lord (same planet describes both layers)")

        return "\n".join(lines)

    def get_chat_insights(self) -> list:
        """Generate proactive insights for the chat system.
        These are observations the AI can declare without being asked.
        """
        results = self.analyze_all()
        insights = []

        q1 = results['q1_foreign']
        if q1['score'] >= 6:
            insights.append({
                'topic': 'foreign',
                'insight': f"Your chart strongly indicates foreign settlement ({q1['verdict']}). "
                           f"Key factors: {', '.join(q1['reasons'][:3])}.",
                'confidence': q1['confidence'],
            })

        q2 = results['q2_career']
        if q2['promotion_windows']:
            best = q2['promotion_windows'][0]
            insights.append({
                'topic': 'career',
                'insight': f"Best career promotion window: {best['md']}-{best['ad']} period "
                           f"({best['start']} to {best['end']}). {best['level']}.",
                'confidence': q2['confidence'],
            })

        q3 = results['q3_direction']
        insights.append({
            'topic': 'direction',
            'insight': f"Your chart's primary direction is {q3['primary']['direction']} "
                       f"(regions: {q3['primary']['regions']}). "
                       f"{q3['native_note']}.",
            'confidence': q3['confidence'],
        })

        q5 = results['q5_partner']
        if q5['name_syllable'].get('syllable'):
            insights.append({
                'topic': 'partner',
                'insight': f"Partner's name likely starts with '{q5['name_syllable']['syllable']}' "
                           f"(from Darakaraka in {q5['name_syllable']['nakshatra']} pada {q5['name_syllable']['pada']}). "
                           f"Nature: {q5['character'].get('nature', '?')}. {q5['partner_origin']}.",
                'confidence': q5['confidence'],
            })

        return insights


# ══════════════════════════════════════════════════════════════════════════════
# DEFERRED #15: Family Migration Convergence (cross-chart shared direction)
# ══════════════════════════════════════════════════════════════════════════════

def family_migration_convergence(chart_a: dict, chart_b: dict, top_n: int = 3) -> dict:
    """Check if two related charts share the same settlement direction.

    When a family member's chart also points to the same direction,
    migration probability increases significantly.

    Args:
        chart_a: First chart (e.g., husband)
        chart_b: Second chart (e.g., wife)
        top_n: Number of top directions to compare

    Returns: {converge, shared_directions, message, chart_a_primary, chart_b_primary}
    """
    dir_a = q3_settlement_direction(chart_a)
    dir_b = q3_settlement_direction(chart_b)

    # Extract top N directions from each
    top_a = [d for d, s in dir_a['all_scores'][:top_n]]
    top_b = [d for d, s in dir_b['all_scores'][:top_n]]

    shared = set(top_a) & set(top_b)

    if shared:
        return {
            'converge': True,
            'shared_directions': list(shared),
            'message': f"Both charts show {', '.join(shared)} in top {top_n} "
                       f"— family migration to that direction is strongly indicated",
            'chart_a_primary': dir_a['primary'],
            'chart_b_primary': dir_b['primary'],
            'confidence': 'HIGH',
        }
    else:
        return {
            'converge': False,
            'shared_directions': [],
            'message': f"Charts point to different directions "
                       f"(A: {dir_a['primary']['direction']}, B: {dir_b['primary']['direction']}). "
                       f"Individual migration more likely than family migration.",
            'chart_a_primary': dir_a['primary'],
            'chart_b_primary': dir_b['primary'],
            'confidence': 'LOW',
        }
