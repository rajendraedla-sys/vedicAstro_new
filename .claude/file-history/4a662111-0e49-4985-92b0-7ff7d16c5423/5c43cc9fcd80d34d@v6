"""
Chart Reasoning Layer for JyotishAI.

Sits between raw compute (shadbala, ashtakavarga, dasha) and LLM narrative.
Instead of dumping 25 raw signals to LLM, this layer:
1. Computes planet effective power (weighted composite)
2. Ranks dominant planets and houses
3. Maps chart patterns to real-life events
4. Finds peak timing windows (dasha × transit intersection)
5. Compresses to 5 weighted signals for LLM

Usage:
    reasoner = ChartReasoner(chart_digest)
    context = reasoner.compress_for_llm("career")
"""

import logging
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# ── Constants ─────────────────────────────────────────────────────────────────

SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}

SIGN_ORDER = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
              "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

EXALTATION = {"Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn", "Mercury": "Virgo",
              "Jupiter": "Cancer", "Venus": "Pisces", "Saturn": "Libra"}
DEBILITATION = {"Sun": "Libra", "Moon": "Scorpio", "Mars": "Cancer", "Mercury": "Pisces",
                "Jupiter": "Capricorn", "Venus": "Virgo", "Saturn": "Aries"}

KENDRA_HOUSES = {1, 4, 7, 10}
TRIKONA_HOUSES = {1, 5, 9}
DUSTHANA_HOUSES = {6, 8, 12}
UPACHAYA_HOUSES = {3, 6, 10, 11}

# Yogakaraka per lagna
YOGAKARAKA = {
    "Aries": None, "Taurus": "Saturn", "Gemini": None, "Cancer": "Mars",
    "Leo": "Mars", "Virgo": None, "Libra": "Saturn", "Scorpio": None,
    "Sagittarius": None, "Capricorn": "Venus", "Aquarius": "Venus", "Pisces": None
}

# Marana Karaka Sthana (planet in worst house)
MKS = {"Sun": 12, "Moon": 8, "Mars": 7, "Mercury": 7, "Jupiter": 3,
       "Venus": 6, "Saturn": 1, "Rahu": 9, "Ketu": 3}

# Event ontology: planet-house patterns → real-life events
EVENT_MAP = {
    "career": {
        ("10th_lord", "kendra"): ["leadership_role", "authority_position", "govt_job"],
        ("10th_lord", "trikona"): ["career_growth_through_merit", "advisory_role"],
        ("10th_lord", "dusthana"): ["career_struggles", "job_dissatisfaction", "behind_scenes_work"],
        ("Sun", "10th"): ["government_career", "leadership", "public_recognition"],
        ("Saturn", "10th"): ["slow_steady_rise", "manufacturing_infrastructure", "structured_corporate_career"],
        ("Mercury", "10th"): ["IT_software_career", "communication_media", "business_consulting"],
        ("Venus", "10th"): ["arts_luxury_design", "hospitality_entertainment", "fashion_beauty"],
        ("Mars", "10th"): ["engineering_military", "surgery_medicine", "competitive_sports"],
        ("Jupiter", "10th"): ["education_law_finance", "banking_advisory", "spiritual_teaching"],
        ("Rahu", "10th"): ["foreign_career", "tech_startup", "unconventional_innovative_path"],
        ("Moon", "10th"): ["public_facing_career", "healthcare_nursing", "food_hospitality"],
        ("Ketu", "10th"): ["research_investigation", "spiritual_healing", "niche_specialization"],
        # Planet in career-adjacent houses
        ("Sun", "9th"): ["international_leadership", "govt_foreign_affairs", "university_professor"],
        ("Mercury", "2nd"): ["banking_finance", "accounting", "speech_writing_career"],
        ("Jupiter", "11th"): ["large_organization_leader", "NGO_philanthropy", "network_based_income"],
        ("Saturn", "11th"): ["delayed_but_large_gains", "corporate_hierarchy", "engineering_management"],
    },
    "marriage": {
        ("7th_lord", "kendra"): ["timely_marriage", "supportive_spouse", "good_partnership"],
        ("7th_lord", "trikona"): ["fortunate_marriage", "spouse_from_good_family"],
        ("7th_lord", "dusthana"): ["delayed_marriage", "marriage_challenges", "separation_risk"],
        ("Venus", "7th"): ["love_marriage", "attractive_spouse", "romantic_life"],
        ("Saturn", "7th"): ["late_marriage", "mature_spouse", "stable_after_35"],
        ("Rahu", "7th"): ["inter_caste_marriage", "foreign_spouse", "unconventional_partner"],
        ("Mars", "7th"): ["manglik_dosha", "passionate_but_conflict", "spouse_surgery_risk"],
        ("Jupiter", "7th"): ["wise_spouse", "religious_partner", "expanded_family"],
    },
    "wealth": {
        ("2nd_lord", "kendra"): ["steady_income", "family_wealth", "good_savings"],
        ("11th_lord", "kendra"): ["high_income", "gains_from_career", "network_wealth"],
        ("2nd_lord", "dusthana"): ["financial_struggles", "debt_risk", "irregular_income"],
        ("Jupiter", "2nd"): ["wealth_through_knowledge", "banking_finance", "teaching_income"],
        ("Venus", "2nd"): ["luxury_lifestyle", "arts_income", "comfortable_wealth"],
        ("Saturn", "11th"): ["delayed_gains_with_effort", "income_after_35", "structured_wealth"],
    },
    "children": {
        ("5th_lord", "kendra"): ["children_timely", "bright_children"],
        ("5th_lord", "dusthana"): ["children_delayed", "complications", "adoption_possible"],
        ("Jupiter", "5th"): ["wise_children", "multiple_children", "son_likely"],
        ("Saturn", "5th"): ["delayed_children", "few_children", "late_parenthood"],
    },
    "health": {
        ("1st_lord", "kendra"): ["good_vitality", "strong_constitution"],
        ("1st_lord", "dusthana"): ["health_concerns", "chronic_issues", "surgery_risk"],
        ("Sun", "1st"): ["strong_constitution", "eye_issues", "pitta_dominance"],
        ("Saturn", "1st"): ["MKS_weak_body", "bone_joint_issues", "slow_recovery"],
    }
}

# ── Functional Nature ─────────────────────────────────────────────────────────

# For each lagna: which houses does each planet lord?
# This determines functional benefic/malefic nature
def _get_houses_ruled(lagna: str, planet: str) -> List[int]:
    """Get houses ruled by a planet for a given lagna."""
    if planet in ("Rahu", "Ketu"):
        return []
    lagna_num = SIGN_ORDER.index(lagna) + 1 if lagna in SIGN_ORDER else 1
    houses = []
    for sign, lord in SIGN_LORDS.items():
        if lord == planet:
            sign_num = SIGN_ORDER.index(sign) + 1
            house = ((sign_num - lagna_num) % 12) + 1
            houses.append(house)
    return sorted(houses)


# Rahu house-specific profiles — Rahu amplifies the house it sits in
RAHU_HOUSE_PROFILES = {
    1: "identity obsession, unconventional appearance, self-reinvention drive",
    2: "wealth obsession, foreign food/speech, family disruption then rebuilding",
    3: "bold communication, media/tech talent, sibling complexity",
    4: "foreign residence, property through unusual means, mother anxiety",
    5: "creative genius OR academic instability, speculative risk-taking, unconventional children",
    6: "victory over enemies, health through alternative means, competitive edge",
    7: "foreign/unconventional spouse, partnership obsession, contractual complexity",
    8: "deep research ability, sudden transformations, occult interest, insurance/inheritance",
    9: "foreign travel/education, unconventional beliefs, father complexity",
    10: "career obsession, unconventional professional path, sudden fame/fall, tech career",
    11: "large network gains, foreign friends, massive ambitions, tech income",
    12: "foreign settlement, spiritual confusion then clarity, hidden expenses, isolation period",
}

KETU_HOUSE_PROFILES = {
    1: "spiritual detachment, past-life wisdom, disinterest in self-presentation",
    2: "speech economy, family detachment, unconventional values",
    3: "courageous but detached, writing talent, sibling distance",
    4: "homelessness feeling, mother's spiritual nature, property complications",
    5: "past-life intelligence, children delays/spiritual children, disinterest in speculation",
    6: "natural healer, immune strength, enemy dissolution",
    7: "partner detachment, spiritual partnership, unconventional marriage dynamic",
    8: "mystical research, past karma resolution, sudden liberation from bondage",
    9: "inherent spiritual wisdom, guru skepticism, unconventional philosophy",
    10: "career detachment, behind-scenes work, spiritual vocation",
    11: "minimal material desire, selective friendships, letting go of ambitions",
    12: "moksha indicator, spiritual liberation, meditation ability, foreign spiritual journey",
}


def get_functional_nature(lagna: str, planet: str) -> str:
    """Determine if planet is functional benefic, malefic, neutral, or yogakaraka for this lagna."""
    if planet == "Rahu":
        return "shadow_planet (amplifier)"
    if planet == "Ketu":
        return "shadow_planet (detacher)"

    if YOGAKARAKA.get(lagna) == planet:
        houses = _get_houses_ruled(lagna, planet)
        return f"YOGAKARAKA ({'+'.join(str(h) for h in houses)} lord)"

    houses = _get_houses_ruled(lagna, planet)
    if not houses:
        return "neutral"

    has_kendra = any(h in KENDRA_HOUSES for h in houses)
    has_trikona = any(h in TRIKONA_HOUSES for h in houses)
    has_dusthana = any(h in DUSTHANA_HOUSES for h in houses)

    if has_trikona and has_kendra:
        return f"strong_benefic ({'+'.join(str(h) for h in houses)} lord)"
    if has_trikona:
        return f"benefic ({'+'.join(str(h) for h in houses)} lord)"
    if has_kendra and not has_dusthana:
        return f"kendra_lord ({'+'.join(str(h) for h in houses)} lord)"
    if has_dusthana and not has_kendra and not has_trikona:
        return f"malefic ({'+'.join(str(h) for h in houses)} lord)"
    return f"mixed ({'+'.join(str(h) for h in houses)} lord)"


# ── Neecha Bhanga ─────────────────────────────────────────────────────────────

def check_neecha_bhanga(chart: dict, planet: str) -> Optional[str]:
    """Check if debilitated planet has cancellation (Neecha Bhanga Raja Yoga)."""
    planets = chart.get("planets", {})
    pdata = planets.get(planet, {})
    sign = pdata.get("sign", "")

    if sign != DEBILITATION.get(planet):
        return None  # Not debilitated

    lagna = chart.get("lagna", chart.get("ascendant", ""))
    cancellation_reasons = []

    # Rule 1: Lord of debilitation sign in kendra from lagna
    deb_sign_lord = SIGN_LORDS.get(sign, "")
    if deb_sign_lord and deb_sign_lord in planets:
        lord_house = planets[deb_sign_lord].get("house")
        if lord_house in KENDRA_HOUSES:
            cancellation_reasons.append(f"{deb_sign_lord} (lord of {sign}) in kendra house {lord_house}")

    # Rule 2: Lord of exaltation sign aspects or is in kendra
    exalt_sign = EXALTATION.get(planet, "")
    exalt_lord = SIGN_LORDS.get(exalt_sign, "")
    if exalt_lord and exalt_lord in planets:
        exalt_house = planets[exalt_lord].get("house")
        if exalt_house in KENDRA_HOUSES:
            cancellation_reasons.append(f"{exalt_lord} (exaltation lord) in kendra house {exalt_house}")

    # Rule 3: Planet that is exalted in the debilitation sign is in kendra from Moon
    # E.g., Mars debilitated in Cancer; Jupiter exalted in Cancer; if Jupiter in kendra from Moon
    for p, ex_sign in EXALTATION.items():
        if ex_sign == sign and p in planets:
            p_house = planets[p].get("house")
            if p_house in KENDRA_HOUSES:
                cancellation_reasons.append(f"{p} (exalted in {sign}) in kendra house {p_house}")

    if cancellation_reasons:
        return "NEECHA BHANGA: " + "; ".join(cancellation_reasons)
    return None


# ── Combustion Check ──────────────────────────────────────────────────────────

COMBUSTION_ORBS = {"Moon": 12, "Mars": 17, "Mercury": 14, "Jupiter": 11, "Venus": 10, "Saturn": 15}

def check_combustion(chart: dict) -> Dict[str, str]:
    """Check which planets are combust (too close to Sun)."""
    planets = chart.get("planets", {})
    sun_data = planets.get("Sun", {})
    sun_long = sun_data.get("longitude", sun_data.get("degree", 0))
    results = {}
    for planet, orb in COMBUSTION_ORBS.items():
        pdata = planets.get(planet, {})
        plong = pdata.get("longitude", pdata.get("degree", 0))
        if plong and sun_long:
            dist = abs(plong - sun_long)
            if dist > 180:
                dist = 360 - dist
            if dist < orb:
                if dist < 0.28:  # Cazimi — in the heart of Sun (very powerful)
                    results[planet] = f"CAZIMI ({dist:.1f}° from Sun — extremely powerful)"
                elif dist < orb / 2:
                    results[planet] = f"DEEPLY COMBUST ({dist:.1f}° from Sun — severely weakened)"
                else:
                    results[planet] = f"COMBUST ({dist:.1f}° from Sun — moderately weakened)"
    return results


# ── Planet Effective Power ────────────────────────────────────────────────────

@dataclass
class PlanetPower:
    planet: str
    score: float  # 0-100 composite
    rank: int = 0
    factors: List[str] = field(default_factory=list)
    functional_nature: str = ""
    dignity: str = ""
    combustion: str = ""
    neecha_bhanga: str = ""
    retrograde: bool = False
    houses_ruled: List[int] = field(default_factory=list)


def compute_planet_effective_power(chart: dict) -> Dict[str, PlanetPower]:
    """
    Weighted composite score for each planet.
    Combines: shadbala + dignity + house position + functional nature + dasha activation + varga.
    Returns dict of planet → PlanetPower.
    """
    planets = chart.get("planets", {})
    lagna = chart.get("lagna", chart.get("ascendant", ""))
    shadbala = chart.get("shadbala", {}).get("planets", {})
    ashtakavarga = chart.get("ashtakavarga", {})
    combustion = check_combustion(chart)
    active_dasha = chart.get("active_dasha", {})
    md_lord = active_dasha.get("maha_dasha", active_dasha.get("md", ""))
    ad_lord = active_dasha.get("antar_dasha", active_dasha.get("ad", ""))

    results = {}

    for pname, pdata in planets.items():
        if pname == "Lagna":
            continue
        if not isinstance(pdata, dict):
            continue

        score = 50.0  # Baseline
        factors = []
        sign = pdata.get("sign", "")
        house = pdata.get("house", 0)

        # 1. Shadbala (0-20 points)
        # Handle both formats: {"Sun": 100.0} (simplified) or {"Sun": {"total_rupas": 7.5}}
        sb_raw = shadbala.get(pname, 0)
        if isinstance(sb_raw, dict):
            rupas = sb_raw.get("total_rupas", 0)
            min_rupas = sb_raw.get("minimum_rupas", 1)
        elif isinstance(sb_raw, (int, float)):
            # Simplified format: 60=debilitated, 100=neutral, 160=exalted
            rupas = sb_raw / 20.0  # Convert to ~3-8 rupa range
            min_rupas = 5.0
        else:
            rupas = 0
            min_rupas = 1
        if rupas > 0:
            ratio = rupas / max(min_rupas, 1)
            sb_score = min(20, ratio * 10)
            score += sb_score - 10  # Normalized around 0
            if ratio >= 1.5:
                factors.append(f"Very strong shadbala ({rupas:.1f} rupas)")
            elif ratio >= 1.0:
                factors.append(f"Adequate shadbala ({rupas:.1f} rupas)")
            elif ratio > 0:
                factors.append(f"Weak shadbala ({rupas:.1f} rupas, needs {min_rupas:.1f})")
                score -= 5

        # 2. Dignity (0-15 points)
        dignity = ""
        if sign == EXALTATION.get(pname, ""):
            dignity = "Exalted"
            score += 15
            factors.append("Exalted")
        elif sign == DEBILITATION.get(pname, ""):
            dignity = "Debilitated"
            score -= 15
            factors.append("Debilitated")
            # Check neecha bhanga
            nb = check_neecha_bhanga(chart, pname)
            if nb:
                score += 10
                factors.append(nb)
        else:
            own_signs = [s for s, lord in SIGN_LORDS.items() if lord == pname]
            if sign in own_signs:
                dignity = "Own sign"
                score += 10
                factors.append("Own sign")

        # 3. House position (0-10 points)
        if house in KENDRA_HOUSES:
            score += 8
            factors.append(f"In kendra house {house}")
        elif house in TRIKONA_HOUSES:
            score += 10
            factors.append(f"In trikona house {house}")
        elif house in DUSTHANA_HOUSES:
            score -= 8
            factors.append(f"In dusthana house {house}")

        # 4. Functional nature (0-15 points)
        func = get_functional_nature(lagna, pname)
        if "YOGAKARAKA" in func:
            score += 15
            factors.append(func)
        elif "strong_benefic" in func or "benefic" in func:
            score += 8
            factors.append(f"Functional {func}")
        elif "malefic" in func:
            score -= 8
            factors.append(f"Functional {func}")

        # 5. Dasha activation (0-15 points)
        if pname == md_lord:
            score += 15
            factors.append("Current Mahadasha lord (ACTIVE)")
        elif pname == ad_lord:
            score += 10
            factors.append("Current Antardasha lord (ACTIVE)")

        # 6. Combustion penalty
        comb = combustion.get(pname, "")
        if "DEEPLY COMBUST" in comb:
            score -= 15
            factors.append(comb)
        elif "COMBUST" in comb:
            score -= 10
            factors.append(comb)
        elif "CAZIMI" in comb:
            score += 10
            factors.append(comb)

        # 7. Retrograde
        retro = pdata.get("retrograde", False)
        if retro:
            factors.append("RETROGRADE (internalized/delayed results)")

        # 8. MKS penalty
        if house == MKS.get(pname, -1):
            score -= 12
            factors.append(f"MARANA KARAKA STHANA (house {house} — weakened)")

        # 9. Rahu/Ketu house-specific profile
        if pname == "Rahu" and house in RAHU_HOUSE_PROFILES:
            factors.append(f"Rahu in H{house}: {RAHU_HOUSE_PROFILES[house]}")
        elif pname == "Ketu" and house in KETU_HOUSE_PROFILES:
            factors.append(f"Ketu in H{house}: {KETU_HOUSE_PROFILES[house]}")

        # Clamp
        score = max(5, min(95, score))

        results[pname] = PlanetPower(
            planet=pname,
            score=score,
            factors=factors,
            functional_nature=func,
            dignity=dignity,
            combustion=comb,
            neecha_bhanga=check_neecha_bhanga(chart, pname) or "",
            retrograde=retro,
            houses_ruled=_get_houses_ruled(lagna, pname),
        )

    # Rank
    sorted_planets = sorted(results.values(), key=lambda p: p.score, reverse=True)
    for i, pp in enumerate(sorted_planets):
        pp.rank = i + 1

    return results


# ── House Strength ────────────────────────────────────────────────────────────

@dataclass
class HouseStrength:
    house: int
    bindus: int = 0
    strength: str = ""  # excellent/strong/average/weak/afflicted
    lord: str = ""
    lord_power: float = 0.0
    planets_in: List[str] = field(default_factory=list)


def compute_house_strengths(chart: dict) -> Dict[int, HouseStrength]:
    """Compute strength for each house using ashtakavarga + lord power."""
    lagna = chart.get("lagna", chart.get("ascendant", ""))
    planets = chart.get("planets", {})
    ashtakavarga = chart.get("ashtakavarga", {})

    # Handle both formats:
    # Format 1 (detailed): {"sarvashtakavarga": {"1": 28, "2": 30, ...}}
    # Format 2 (simplified): {"Sun": {"house_1": 4, ...}, "Moon": {...}}
    sav = ashtakavarga.get("sarvashtakavarga", {})
    if not sav and ashtakavarga:
        # Compute SAV from per-planet BAV (sum all planets per house)
        sav = {}
        for planet_name, planet_scores in ashtakavarga.items():
            if isinstance(planet_scores, dict):
                for house_key, bindus in planet_scores.items():
                    # Handle "house_1" or "1" key format
                    h_num = house_key.replace("house_", "") if "house_" in str(house_key) else str(house_key)
                    try:
                        h_int = int(h_num)
                        sav[str(h_int)] = sav.get(str(h_int), 0) + (bindus if isinstance(bindus, (int, float)) else 0)
                    except (ValueError, TypeError):
                        pass

    planet_powers = compute_planet_effective_power(chart)

    houses = {}
    for h in range(1, 13):
        # Bindus
        bindus = sav.get(str(h), sav.get(h, 0))
        if isinstance(bindus, str):
            try:
                bindus = int(bindus)
            except ValueError:
                bindus = 0

        # Strength category
        if bindus >= 30:
            strength = "excellent"
        elif bindus >= 25:
            strength = "strong"
        elif bindus >= 20:
            strength = "average"
        elif bindus >= 15:
            strength = "weak"
        else:
            strength = "afflicted" if bindus > 0 else "unknown"

        # Lord
        lagna_idx = SIGN_ORDER.index(lagna) if lagna in SIGN_ORDER else 0
        house_sign = SIGN_ORDER[(lagna_idx + h - 1) % 12]
        lord = SIGN_LORDS.get(house_sign, "")
        lord_power = planet_powers.get(lord, PlanetPower(planet=lord, score=50)).score

        # Planets in this house
        planets_in = [p for p, d in planets.items()
                      if isinstance(d, dict) and d.get("house") == h and p != "Lagna"]

        houses[h] = HouseStrength(
            house=h, bindus=bindus, strength=strength,
            lord=lord, lord_power=lord_power, planets_in=planets_in
        )

    return houses


# ── Event Mapping ─────────────────────────────────────────────────────────────

def map_to_life_events(chart: dict, topic: str) -> List[Tuple[str, float]]:
    """Map chart patterns to real-life events with probability scores."""
    events = EVENT_MAP.get(topic, {})
    if not events:
        return []

    planets = chart.get("planets", {})
    lagna = chart.get("lagna", chart.get("ascendant", ""))
    planet_powers = compute_planet_effective_power(chart)
    results = []

    topic_houses = {"career": 10, "marriage": 7, "wealth": 2, "children": 5, "health": 1}
    main_house = topic_houses.get(topic, 10)

    for (pattern_planet, pattern_position), event_list in events.items():
        score = 0.0

        # Check lord patterns (e.g., "10th_lord" in "kendra")
        if pattern_planet.endswith("_lord"):
            house_num = int(pattern_planet.replace("th_lord", "").replace("st_lord", "").replace("nd_lord", "").replace("rd_lord", ""))
            lagna_idx = SIGN_ORDER.index(lagna) if lagna in SIGN_ORDER else 0
            house_sign = SIGN_ORDER[(lagna_idx + house_num - 1) % 12]
            lord = SIGN_LORDS.get(house_sign, "")
            if lord in planets:
                lord_house = planets[lord].get("house", 0)
                if pattern_position == "kendra" and lord_house in KENDRA_HOUSES:
                    score = 0.8
                elif pattern_position == "trikona" and lord_house in TRIKONA_HOUSES:
                    score = 0.7
                elif pattern_position == "dusthana" and lord_house in DUSTHANA_HOUSES:
                    score = 0.6
        else:
            # Check planet-in-house patterns (e.g., "Sun" in "10th")
            planet_name = pattern_planet
            target_house = int(pattern_position.replace("th", "").replace("st", "").replace("nd", "").replace("rd", ""))
            if planet_name in planets:
                actual_house = planets[planet_name].get("house", 0)
                if actual_house == target_house:
                    pp = planet_powers.get(planet_name)
                    score = 0.7 + (pp.score / 100 * 0.3 if pp else 0)

        if score > 0.3:
            for event in event_list:
                results.append((event.replace("_", " "), score))

    results.sort(key=lambda x: -x[1])
    return results[:8]


# ── Peak Window Detection ─────────────────────────────────────────────────────

def find_peak_windows(chart: dict, topic: str) -> List[Dict]:
    """Find timing windows where dasha + transit + strength converge."""
    # Simplified: identify if current dasha lord is connected to topic house
    topic_houses = {"career": [10, 6, 2], "marriage": [7, 2, 11], "wealth": [2, 11, 5],
                    "children": [5, 9], "health": [1, 6, 8]}
    target_houses = topic_houses.get(topic, [10])

    active_dasha = chart.get("active_dasha", {})
    md = active_dasha.get("maha_dasha", "")
    ad = active_dasha.get("antar_dasha", "")
    lagna = chart.get("lagna", chart.get("ascendant", ""))

    windows = []

    # Check if MD lord is connected to topic
    md_houses = _get_houses_ruled(lagna, md)
    md_connected = any(h in target_houses for h in md_houses)

    ad_houses = _get_houses_ruled(lagna, ad)
    ad_connected = any(h in target_houses for h in ad_houses)

    if md_connected and ad_connected:
        windows.append({
            "type": "dasha_alignment",
            "strength": "strong",
            "reason": f"Both MD ({md}, rules {md_houses}) and AD ({ad}, rules {ad_houses}) connected to {topic} houses {target_houses}",
        })
    elif md_connected or ad_connected:
        connected = md if md_connected else ad
        windows.append({
            "type": "partial_dasha",
            "strength": "moderate",
            "reason": f"{connected} dasha connected to {topic} houses, but other period is neutral",
        })

    # Check gochara
    gochara = chart.get("gochara", {})
    if gochara:
        for planet in ["Jupiter", "Saturn"]:
            g = gochara.get(planet, {})
            house_from_moon = g.get("house_from_moon", 0)
            if house_from_moon in target_houses:
                windows.append({
                    "type": "transit_support",
                    "strength": "favorable" if g.get("is_favorable") else "mixed",
                    "reason": f"{planet} transiting house {house_from_moon} from Moon supports {topic}",
                })

    return windows


# ── LLM Context Compression ──────────────────────────────────────────────────

class ChartReasoner:
    """Main reasoning interface — compresses chart analysis for LLM."""

    def __init__(self, chart: dict):
        self.chart = chart
        self.lagna = chart.get("lagna", chart.get("ascendant", ""))
        self.planet_powers = compute_planet_effective_power(chart)
        self.house_strengths = compute_house_strengths(chart)
        self.combustion = check_combustion(chart)

    def get_dominant_planets(self, top_n: int = 3) -> List[PlanetPower]:
        """Top N most powerful planets."""
        return sorted(self.planet_powers.values(), key=lambda p: p.score, reverse=True)[:top_n]

    def get_dominant_houses(self, top_n: int = 2) -> List[HouseStrength]:
        """Top N strongest houses."""
        valid = [h for h in self.house_strengths.values() if h.bindus > 0]
        return sorted(valid, key=lambda h: h.bindus, reverse=True)[:top_n]

    def get_weakest_houses(self, top_n: int = 2) -> List[HouseStrength]:
        """Bottom N weakest houses."""
        valid = [h for h in self.house_strengths.values() if h.bindus > 0]
        return sorted(valid, key=lambda h: h.bindus)[:top_n]

    def compress_for_llm(self, topic: str) -> str:
        """
        Compress chart analysis into focused context for LLM.
        Returns a string with 5 weighted signals + event mapping + timing.
        """
        lines = []

        # 1. DOMINANT INFLUENCES
        top3 = self.get_dominant_planets(3)
        lines.append("=== DOMINANT PLANETS (ranked by effective power) ===")
        for pp in top3:
            nature_str = pp.functional_nature
            factors_str = "; ".join(pp.factors[:4])
            lines.append(f"  #{pp.rank} {pp.planet} (power: {pp.score:.0f}/100, {nature_str}): {factors_str}")

        # 2. HOUSE STRENGTH for topic
        topic_houses_map = {"career": [10], "marriage": [7], "wealth": [2, 11],
                            "children": [5], "health": [1, 6], "education": [4, 5]}
        relevant_houses = topic_houses_map.get(topic, [10])
        lines.append(f"\n=== HOUSE STRENGTH for {topic.upper()} ===")
        for h in relevant_houses:
            hs = self.house_strengths.get(h)
            if hs:
                planets_str = f", planets: {', '.join(hs.planets_in)}" if hs.planets_in else ""
                lines.append(f"  House {h}: {hs.bindus} bindus ({hs.strength}), lord {hs.lord} (power {hs.lord_power:.0f}/100){planets_str}")

        # 3. FUNCTIONAL NATURE of key planets
        lines.append(f"\n=== FUNCTIONAL ROLES for {self.lagna} LAGNA ===")
        for pname in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
            pp = self.planet_powers.get(pname)
            if pp:
                lines.append(f"  {pname}: {pp.functional_nature}, houses ruled: {pp.houses_ruled}")

        # 4. SPECIAL CONDITIONS (combustion, neecha bhanga, MKS, retrograde)
        specials = []
        for pname, pp in self.planet_powers.items():
            if pp.combustion:
                specials.append(f"  {pname}: {pp.combustion}")
            if pp.neecha_bhanga:
                specials.append(f"  {pname}: {pp.neecha_bhanga}")
            if pp.retrograde:
                specials.append(f"  {pname}: RETROGRADE")
            if f"MARANA KARAKA STHANA" in " ".join(pp.factors):
                specials.append(f"  {pname}: MKS — severely weakened in house {self.chart.get('planets',{}).get(pname,{}).get('house','?')}")
        if specials:
            lines.append("\n=== SPECIAL CONDITIONS ===")
            lines.extend(specials)

        # 5. EVENT MAPPING
        events = map_to_life_events(self.chart, topic)
        if events:
            lines.append(f"\n=== LIKELY LIFE EVENTS for {topic.upper()} (ranked by probability) ===")
            for event, prob in events[:5]:
                lines.append(f"  {event}: {prob:.0%} probability")

        # 6. TIMING WINDOWS
        windows = find_peak_windows(self.chart, topic)
        if windows:
            lines.append(f"\n=== TIMING ASSESSMENT ===")
            for w in windows[:3]:
                lines.append(f"  [{w['strength'].upper()}] {w['reason']}")

        # 7. CURRENT TRANSITS + FUTURE SIGN CHANGES (Issue 10)
        transit_lines = self._get_transit_forecast()
        if transit_lines:
            lines.append(f"\n=== CURRENT TRANSITS & UPCOMING CHANGES ===")
            lines.extend(transit_lines)

        # 8. RETROGRADE PLANETS (Issue 12 — already in factors but make prominent)
        retro_planets = [f"{p}: RETROGRADE — delayed/internalized {p} results"
                         for p, pp in self.planet_powers.items() if pp.retrograde]
        if retro_planets:
            lines.append(f"\n=== RETROGRADE STATUS ===")
            lines.extend(f"  {r}" for r in retro_planets)

        # 9. MKS IN FINDINGS (Issue 27) — already in SPECIAL CONDITIONS above

        # 10. NAKSHATRA INTERPRETATION for key planets (Issue 28)
        nak_lines = self._get_nakshatra_context()
        if nak_lines:
            lines.append(f"\n=== KEY NAKSHATRA INTERPRETATION ===")
            lines.extend(nak_lines)

        # 11. RAHU-KETU AXIS (Issue 35)
        axis = self._get_rahu_ketu_axis()
        if axis:
            lines.append(f"\n=== RAHU-KETU KARMIC AXIS ===")
            lines.append(f"  {axis}")

        # 12. PARIVARTANA (Exchange) YOGAS (Issue 14)
        exchanges = self._detect_parivartana()
        if exchanges:
            lines.append("\n=== PARIVARTANA (MUTUAL EXCHANGE) YOGAS ===")
            for ex in exchanges:
                lines.append(f"  {ex}")

        # 10. DIVISIONAL CHART DATA — D9 for marriage, D10 for career (Issues 21, 22)
        div_lines = self._get_divisional_context(topic)
        if div_lines:
            lines.append(f"\n=== DIVISIONAL CHART ANALYSIS ===")
            lines.extend(div_lines)

        # 11. THREE-LEVEL DASHA RULE (Issue 23)
        dasha_connection = self._check_three_level_dasha(topic)
        if dasha_connection:
            lines.append(f"\n=== THREE-LEVEL DASHA CONNECTION to {topic.upper()} ===")
            lines.append(f"  {dasha_connection}")

        # 12. DASHA-TRANSIT CROSS-TIMING (Issue 13)
        cross = self._find_dasha_transit_convergence(topic)
        if cross:
            lines.append(f"\n=== DASHA-TRANSIT CONVERGENCE ===")
            for c in cross:
                lines.append(f"  {c}")

        return "\n".join(lines)

    def _detect_parivartana(self) -> List[str]:
        """Detect mutual exchange yogas between planets."""
        planets = self.chart.get("planets", {})
        exchanges = []
        checked = set()
        for pname, pdata in planets.items():
            if pname in ("Lagna", "Rahu", "Ketu") or not isinstance(pdata, dict):
                continue
            p_sign = pdata.get("sign", "")
            p_sign_lord = SIGN_LORDS.get(p_sign, "")
            if p_sign_lord and p_sign_lord != pname and p_sign_lord in planets:
                other = planets[p_sign_lord]
                if isinstance(other, dict):
                    other_sign = other.get("sign", "")
                    other_sign_lord = SIGN_LORDS.get(other_sign, "")
                    pair = tuple(sorted([pname, p_sign_lord]))
                    if other_sign_lord == pname and pair not in checked:
                        checked.add(pair)
                        h1 = pdata.get("house", "?")
                        h2 = other.get("house", "?")
                        exchanges.append(
                            f"{pname} (H{h1}) ↔ {p_sign_lord} (H{h2}): mutual exchange — "
                            f"acts as if both in each other's house, strengthens houses {h1} and {h2}"
                        )
        return exchanges

    def _get_divisional_context(self, topic: str) -> List[str]:
        """Get D9/D10 context relevant to topic."""
        lines = []
        planets = self.chart.get("planets", {})

        if topic in ("marriage", "children", "spirituality"):
            # D9 Navamsa for marriage
            d9 = self.chart.get("d9_positions", self.chart.get("navamsa", {}))
            if not d9:
                try:
                    from divisional_charts import compute_all_d9_positions
                    longs = {p: d for p, d in planets.items() if isinstance(d, dict) and "longitude" in d}
                    if longs:
                        d9 = compute_all_d9_positions(longs)
                except ImportError:
                    pass
            if d9:
                lines.append("  D9 NAVAMSA (marriage & soul chart):")
                for key_planet in ["Venus", "Jupiter", "Moon"]:
                    d9p = d9.get(key_planet, {})
                    if d9p:
                        varg = " [VARGOTTAMA]" if d9p.get("is_vargottama") else ""
                        d9_sign = d9p.get("d9_sign", "?")
                        d9_dig = d9p.get("d9_dignity", "")
                        lines.append(f"    {key_planet}: D9 {d9_sign} {d9_dig}{varg}")
                # Marriage indicators
                try:
                    from divisional_charts import get_d9_marriage_indicators
                    lagna_num = SIGN_ORDER.index(self.lagna) + 1 if self.lagna in SIGN_ORDER else 1
                    indicators = get_d9_marriage_indicators(d9, lagna_num)
                    strength = indicators.get("marriage_strength", "unknown")
                    lines.append(f"    Marriage D9 strength: {strength}")
                except (ImportError, Exception):
                    pass

        if topic in ("career", "wealth", "education"):
            # D10 Dashamsa for career
            lines.append("  D10 DASHAMSA (career chart):")
            for key_planet in ["Sun", "Saturn", "Mercury", "Jupiter"]:
                pdata = planets.get(key_planet, {})
                if isinstance(pdata, dict) and "longitude" in pdata:
                    try:
                        from divisional_charts import compute_d10_dashamsa
                        d10 = compute_d10_dashamsa(pdata["longitude"])
                        lines.append(f"    {key_planet}: D10 {d10.get('d10_sign', '?')} (lord: {d10.get('d10_lord', '?')})")
                    except (ImportError, Exception):
                        pass
        return lines

    def _check_three_level_dasha(self, topic: str) -> str:
        """Check if MD + AD + PAD all connect to the topic's houses."""
        active = self.chart.get("active_dasha", {})
        md = active.get("maha_dasha", active.get("md", ""))
        ad = active.get("antar_dasha", active.get("ad", ""))
        pad = active.get("pratyantardasha", active.get("pad", ""))

        topic_houses_map = {"career": [10, 6, 2], "marriage": [7, 2, 11], "wealth": [2, 11, 5],
                            "children": [5, 9], "health": [1, 6, 8], "education": [4, 5, 9]}
        target = topic_houses_map.get(topic, [])
        if not target:
            return ""

        connections = []
        for level, lord in [("MD", md), ("AD", ad), ("PAD", pad)]:
            if not lord:
                continue
            houses = _get_houses_ruled(self.lagna, lord)
            connected = [h for h in houses if h in target]
            planets = self.chart.get("planets", {})
            pdata = planets.get(lord, {})
            in_house = pdata.get("house", 0) if isinstance(pdata, dict) else 0
            house_connected = in_house in target

            if connected or house_connected:
                reason = f"rules {connected}" if connected else ""
                if house_connected:
                    reason += f"{' + ' if reason else ''}placed in H{in_house}"
                connections.append(f"{level} {lord} → connected ({reason})")
            else:
                connections.append(f"{level} {lord} → NOT connected to {topic} houses {target}")

        if len(connections) >= 2:
            all_connected = sum(1 for c in connections if "NOT connected" not in c)
            if all_connected == 3:
                return f"STRONG: All 3 levels connected — {'; '.join(connections)}"
            elif all_connected == 2:
                return f"MODERATE: 2 of 3 levels connected — {'; '.join(connections)}"
            else:
                return f"WEAK: Only {all_connected} of 3 levels connected — {'; '.join(connections)}"
        return "; ".join(connections) if connections else ""

    def _find_dasha_transit_convergence(self, topic: str) -> List[str]:
        """Find when dasha activation and transit support coincide."""
        results = []
        try:
            from gochara import get_current_planetary_positions, TRANSIT_DURATION_DAYS
            from datetime import datetime, timedelta

            topic_houses_map = {"career": [10], "marriage": [7], "wealth": [2, 11],
                                "children": [5], "health": [1]}
            target = topic_houses_map.get(topic, [10])
            natal_moon = self.chart.get("planets", {}).get("Moon", {}).get("sign", "")
            if not natal_moon:
                return results
            moon_num = SIGN_ORDER.index(natal_moon) + 1 if natal_moon in SIGN_ORDER else 1

            positions = get_current_planetary_positions()
            active = self.chart.get("active_dasha", {})
            md = active.get("maha_dasha", "")

            for planet in ["Jupiter", "Saturn"]:
                pos = positions.get(planet, {})
                if not pos:
                    continue
                sign_num = pos.get("sign_num", 1)
                house_from_moon = ((sign_num - moon_num) % 12) + 1

                # Check if transit planet hits topic house while dasha is related
                if house_from_moon in target:
                    md_houses = _get_houses_ruled(self.lagna, md)
                    md_related = any(h in target for h in md_houses)
                    if md_related:
                        results.append(
                            f"CONVERGENCE: {planet} transiting house {house_from_moon} (from Moon) = {topic} house, "
                            f"WHILE {md} MD also connected to {topic} — peak activation window NOW"
                        )
                else:
                    # When will it reach target house?
                    for th in target:
                        target_sign_num = ((moon_num + th - 2) % 12) + 1
                        signs_away = (target_sign_num - sign_num) % 12
                        if signs_away > 0:
                            days = signs_away * TRANSIT_DURATION_DAYS.get(planet, 365)
                            future_date = datetime.now() + timedelta(days=days)
                            if days < 1095:  # Within 3 years
                                results.append(
                                    f"{planet} will transit {topic} house ({th} from Moon) around "
                                    f"{future_date.strftime('%B %Y')} — watch for activation"
                                )
        except Exception as e:
            pass
        return results[:3]

    def _get_nakshatra_context(self) -> List[str]:
        """Get nakshatra interpretation for key planets (Issue 28)."""
        lines = []
        planets = self.chart.get("planets", {})

        # Key planets: Lagna lord, Moon, 10th lord
        lagna_lord = SIGN_LORDS.get(self.lagna, "")
        key_planets = {"Moon": "mind & emotions", lagna_lord: "lagna lord (life approach)"}

        # 10th house lord
        lagna_idx = SIGN_ORDER.index(self.lagna) if self.lagna in SIGN_ORDER else 0
        tenth_sign = SIGN_ORDER[(lagna_idx + 9) % 12]
        tenth_lord = SIGN_LORDS.get(tenth_sign, "")
        if tenth_lord:
            key_planets[tenth_lord] = "10th lord (career)"

        for planet, role in key_planets.items():
            pdata = planets.get(planet, {})
            if isinstance(pdata, dict):
                nak = pdata.get("nakshatra", "")
                if nak:
                    lines.append(f"  {planet} ({role}) in {nak} nakshatra")

        return lines

    def _get_rahu_ketu_axis(self) -> str:
        """Get Rahu-Ketu karmic axis interpretation (Issue 35)."""
        planets = self.chart.get("planets", {})
        rahu = planets.get("Rahu", {})
        ketu = planets.get("Ketu", {})
        if not isinstance(rahu, dict) or not isinstance(ketu, dict):
            return ""

        rahu_house = rahu.get("house", 0)
        ketu_house = ketu.get("house", 0)
        if not rahu_house or not ketu_house:
            return ""

        axis_meanings = {
            (1, 7): "Self vs Partnership — learning to balance independence with cooperation",
            (7, 1): "Partnership vs Self — learning to assert yourself within relationships",
            (2, 8): "Personal wealth vs Shared resources — transformation through finances",
            (8, 2): "Shared resources vs Personal wealth — deep transformation, inheritance",
            (3, 9): "Communication vs Wisdom — balancing practical skills with higher knowledge",
            (9, 3): "Wisdom vs Communication — sharing philosophical insights practically",
            (4, 10): "Home vs Career — balancing private life with public responsibilities",
            (10, 4): "Career vs Home — ambition driving away from emotional roots",
            (5, 11): "Creativity vs Community — personal expression within larger networks",
            (11, 5): "Community vs Creativity — social gains informing personal expression",
            (6, 12): "Service vs Spirituality — practical work evolving into spiritual service",
            (12, 6): "Spirituality vs Service — transcendence grounded in daily discipline",
        }

        meaning = axis_meanings.get((rahu_house, ketu_house), "")
        if not meaning:
            meaning = f"Rahu in H{rahu_house} (material growth area) / Ketu in H{ketu_house} (past life mastery area)"
        else:
            meaning = f"H{rahu_house}/H{ketu_house} axis: {meaning}"

        return meaning

    def _get_transit_forecast(self) -> List[str]:
        """Get current transits with estimated future sign-change dates."""
        lines = []
        try:
            from gochara import get_current_planetary_positions, TRANSIT_DURATION_DAYS
            from datetime import datetime, timedelta

            positions = get_current_planetary_positions()
            natal_moon = self.chart.get("planets", {}).get("Moon", {}).get("sign", "")

            if not positions or not natal_moon:
                return lines

            moon_num = SIGN_ORDER.index(natal_moon) + 1 if natal_moon in SIGN_ORDER else 1

            for planet in ["Jupiter", "Saturn", "Rahu", "Ketu"]:
                pos = positions.get(planet, {})
                if not pos:
                    continue
                sign = pos.get("sign", "")
                degree = pos.get("degree", 0)
                sign_num = pos.get("sign_num", SIGN_ORDER.index(sign) + 1 if sign in SIGN_ORDER else 1)

                # House from Moon
                house_from_moon = ((sign_num - moon_num) % 12) + 1

                # Estimate days until sign change
                remaining_degrees = 30 - degree
                avg_days_per_sign = TRANSIT_DURATION_DAYS.get(planet, 365)
                days_remaining = int(remaining_degrees / 30 * avg_days_per_sign)
                next_sign_date = datetime.now() + timedelta(days=days_remaining)
                next_sign = SIGN_ORDER[(SIGN_ORDER.index(sign) + 1) % 12] if sign in SIGN_ORDER else "?"
                next_house = ((sign_num + 1 - moon_num) % 12) + 1

                lines.append(
                    f"  {planet}: currently in {sign} (house {house_from_moon} from Moon, {degree:.0f}°) "
                    f"→ moves to {next_sign} (house {next_house}) around {next_sign_date.strftime('%B %Y')}"
                )

        except Exception as e:
            lines.append(f"  Transit data unavailable: {e}")

        return lines
