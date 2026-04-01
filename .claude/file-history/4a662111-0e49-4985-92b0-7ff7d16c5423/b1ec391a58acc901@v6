"""
Chart Spectrum Analyzer — Deep Matrix Analysis Against RAG.

Like passing sunlight through a prism to reveal true colors, this module
decomposes a chart into ~150 atomic patterns and queries the ENTIRE
knowledge base for each one. The result is a complete "spectrum" of
everything the 186 classical texts say about THIS specific chart.

Architecture:
  1. DECOMPOSE: Extract every meaningful pattern from the chart
     - Planet-in-sign (9), planet-in-house (9), planet-in-nakshatra (9)
     - Vedic aspects (Mars 4/8, Jupiter 5/9, Saturn 3/10, all 7th)
     - Conjunctions (planets in same house)
     - House lord placements (12 lords × actual house)
     - Yogakaraka interactions
     - Rahu/Ketu axis patterns
     - Combustion pairs, retrograde effects
     - D9 navamsa positions, D10 dashamsa positions
     - Dasha lord interactions with houses
  2. QUERY: Batch-search Qdrant for ALL patterns (~150 queries)
  3. COLLECT: Merge all results into a single scored knowledge pool
  4. FILTER: Any topic pulls from this pre-computed spectrum

Usage:
    spectrum = ChartSpectrum(chart_digest)
    spectrum.compute()  # ~3-5 seconds, runs once per chart
    career_knowledge = spectrum.filter_by_topic("career", top_k=10)
    marriage_knowledge = spectrum.filter_by_topic("marriage", top_k=10)
"""

import logging
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from collections import defaultdict

logger = logging.getLogger(__name__)

SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
}
SIGN_ORDER = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
              "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

HOUSE_TOPICS = {
    1: ["personality", "health", "self"], 2: ["wealth", "family", "speech"],
    3: ["courage", "siblings", "communication"], 4: ["education", "mother", "property", "happiness"],
    5: ["children", "intelligence", "creativity", "education"], 6: ["enemies", "health", "service", "competition"],
    7: ["marriage", "partnership", "spouse", "business"], 8: ["longevity", "transformation", "occult", "inheritance"],
    9: ["fortune", "father", "dharma", "travel", "higher_education"], 10: ["career", "profession", "authority", "fame"],
    11: ["gains", "income", "friends", "ambitions"], 12: ["losses", "foreign", "spirituality", "isolation", "expenses"]
}

# Vedic aspect rules: every planet aspects 7th; Mars also 4th/8th; Jupiter 5th/9th; Saturn 3rd/10th
SPECIAL_ASPECTS = {
    "Mars": [4, 7, 8], "Jupiter": [5, 7, 9], "Saturn": [3, 7, 10],
    "Rahu": [5, 7, 9], "Ketu": [5, 7, 9],
}

YOGAKARAKA = {
    "Aries": None, "Taurus": "Saturn", "Gemini": None, "Cancer": "Mars",
    "Leo": "Mars", "Virgo": None, "Libra": "Saturn", "Scorpio": None,
    "Sagittarius": None, "Capricorn": "Venus", "Aquarius": "Venus", "Pisces": None
}

EXALTATION = {"Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn", "Mercury": "Virgo",
              "Jupiter": "Cancer", "Venus": "Pisces", "Saturn": "Libra"}
DEBILITATION = {"Sun": "Libra", "Moon": "Scorpio", "Mars": "Cancer", "Mercury": "Pisces",
                "Jupiter": "Capricorn", "Venus": "Virgo", "Saturn": "Aries"}

COMBUSTION_ORBS = {"Moon": 12, "Mars": 17, "Mercury": 14, "Jupiter": 11, "Venus": 10, "Saturn": 15}


@dataclass
class SpectrumEntry:
    """One piece of knowledge matched to a chart pattern."""
    text: str
    score: float
    pattern: str          # The chart pattern that triggered this match
    pattern_type: str     # planet_sign, aspect, conjunction, lord_placement, yoga, etc.
    source: str
    houses_involved: List[int] = field(default_factory=list)
    planets_involved: List[str] = field(default_factory=list)
    topics: List[str] = field(default_factory=list)  # Derived from houses_involved


@dataclass
class ChartPattern:
    """An atomic chart pattern to query against knowledge base."""
    query: str
    pattern_type: str
    houses: List[int] = field(default_factory=list)
    planets: List[str] = field(default_factory=list)
    priority: float = 1.0  # Higher = more important pattern


class ChartSpectrum:
    """Decomposes a chart into patterns and queries entire knowledge base."""

    def __init__(self, chart: dict):
        self.chart = chart
        self.lagna = chart.get("lagna", chart.get("ascendant", ""))
        self.planets = chart.get("planets", {})
        self.active_dasha = chart.get("active_dasha", {})
        self.md_lord = self.active_dasha.get("maha_dasha", "")
        self.ad_lord = self.active_dasha.get("antar_dasha", "")

        self._patterns: List[ChartPattern] = []
        self._spectrum: List[SpectrumEntry] = []
        self._computed = False

    def _house_sign(self, house: int) -> str:
        if self.lagna in SIGN_ORDER:
            return SIGN_ORDER[(SIGN_ORDER.index(self.lagna) + house - 1) % 12]
        return ""

    def _house_lord(self, house: int) -> str:
        return SIGN_LORDS.get(self._house_sign(house), "")

    def _planet_houses_ruled(self, planet: str) -> List[int]:
        if planet in ("Rahu", "Ketu"):
            return []
        if self.lagna not in SIGN_ORDER:
            return []
        lagna_idx = SIGN_ORDER.index(self.lagna)
        houses = []
        for sign, lord in SIGN_LORDS.items():
            if lord == planet:
                h = ((SIGN_ORDER.index(sign) - lagna_idx) % 12) + 1
                houses.append(h)
        return sorted(houses)

    # ── PHASE 1: DECOMPOSE ────────────────────────────────────────────────

    def decompose(self):
        """Extract ALL meaningful patterns from the chart — PVR-level analysis.

        D1 Layer: placements, aspects, conjunctions, lords, yogakaraka, nodes
        Divisional Layer: D9 marriage, D10 career, D7 children
        Special Lagnas: Arudha (AL), Upapada (UL), Hora (HL), Ghati (GL)
        Jaimini: Atmakaraka, Amatyakaraka, Darakaraka, Karakamsa
        Strength: Shadbala adequacy, Ashtakavarga gates
        Timing: Dasha lords, Sade-Sati, transit gates
        """
        self._patterns = []

        # D1 Rasi Chart
        self._add_planet_placements()
        self._add_aspects()
        self._add_conjunctions()
        self._add_lord_placements()
        self._add_yogakaraka_patterns()
        self._add_rahu_ketu_patterns()
        self._add_combustion_patterns()
        self._add_retrograde_patterns()
        self._add_stellium_patterns()

        # Divisional Charts
        self._add_divisional_patterns()
        self._add_d10_patterns()
        self._add_d7_patterns()

        # Special Lagnas
        self._add_special_lagna_patterns()

        # Jaimini System
        self._add_jaimini_patterns()

        # Strength Analysis
        self._add_shadbala_patterns()
        self._add_ashtakavarga_patterns()

        # Timing
        self._add_dasha_patterns()
        self._add_sade_sati_patterns()

        # Additional Divisional Charts
        self._add_d5_d6_patterns()

        # PVR Advanced Techniques
        self._add_argala_patterns()
        self._add_badhaka_patterns()
        self._add_arudha_pada_patterns()
        self._add_dasha_lagna_patterns()
        self._add_nakshatra_dasha_patterns()

        logger.info(f"Decomposed chart into {len(self._patterns)} atomic patterns")

    def _add_planet_placements(self):
        """9 planets × (sign + house + nakshatra) = ~27 patterns."""
        for pname, pdata in self.planets.items():
            if pname == "Lagna" or not isinstance(pdata, dict):
                continue
            sign = pdata.get("sign", "")
            house = pdata.get("house", 0)
            nak = pdata.get("nakshatra", "")
            dignity = ""
            if sign == EXALTATION.get(pname, ""):
                dignity = "exalted"
            elif sign == DEBILITATION.get(pname, ""):
                dignity = "debilitated"

            # Planet in sign
            if sign:
                q = f"{pname} in {sign}"
                if dignity:
                    q += f" {dignity}"
                self._patterns.append(ChartPattern(
                    query=q, pattern_type="planet_sign",
                    houses=[house], planets=[pname], priority=1.0
                ))

            # Planet in house
            if house:
                topics = HOUSE_TOPICS.get(house, [])
                self._patterns.append(ChartPattern(
                    query=f"{pname} in {house}th house {' '.join(topics[:2])}",
                    pattern_type="planet_house",
                    houses=[house], planets=[pname], priority=1.2
                ))

            # Planet in nakshatra
            if nak:
                self._patterns.append(ChartPattern(
                    query=f"{pname} in {nak} nakshatra characteristics",
                    pattern_type="planet_nakshatra",
                    houses=[house], planets=[pname], priority=0.8
                ))

    def _add_aspects(self):
        """Vedic aspects: every planet 7th, Mars 4/8, Jupiter 5/9, Saturn 3/10."""
        for pname, pdata in self.planets.items():
            if pname == "Lagna" or not isinstance(pdata, dict):
                continue
            house = pdata.get("house", 0)
            if not house:
                continue

            aspect_houses = SPECIAL_ASPECTS.get(pname, [7])
            if 7 not in aspect_houses:
                aspect_houses = [7] + aspect_houses

            for asp in aspect_houses:
                target_house = ((house - 1 + asp) % 12) + 1
                target_topics = HOUSE_TOPICS.get(target_house, [])

                # Check if any planet is in the aspected house
                aspected_planets = [p for p, d in self.planets.items()
                                    if isinstance(d, dict) and d.get("house") == target_house and p != "Lagna"]

                if aspected_planets:
                    for ap in aspected_planets:
                        self._patterns.append(ChartPattern(
                            query=f"{pname} aspects {ap} in {target_house}th house {target_topics[0] if target_topics else ''}",
                            pattern_type="aspect",
                            houses=[house, target_house], planets=[pname, ap],
                            priority=1.3 if asp != 7 else 1.0
                        ))
                else:
                    self._patterns.append(ChartPattern(
                        query=f"{pname} aspects {target_house}th house {target_topics[0] if target_topics else ''}",
                        pattern_type="aspect_house",
                        houses=[house, target_house], planets=[pname],
                        priority=0.7
                    ))

    def _add_conjunctions(self):
        """Planets in same house."""
        house_planets = defaultdict(list)
        for pname, pdata in self.planets.items():
            if pname == "Lagna" or not isinstance(pdata, dict):
                continue
            h = pdata.get("house", 0)
            if h:
                house_planets[h].append(pname)

        for house, plist in house_planets.items():
            if len(plist) >= 2:
                for i in range(len(plist)):
                    for j in range(i + 1, len(plist)):
                        topics = HOUSE_TOPICS.get(house, [])
                        self._patterns.append(ChartPattern(
                            query=f"{plist[i]} conjunct {plist[j]} in {house}th house {topics[0] if topics else ''}",
                            pattern_type="conjunction",
                            houses=[house], planets=[plist[i], plist[j]],
                            priority=1.5  # Conjunctions are very important
                        ))

    def _add_lord_placements(self):
        """12 house lords × actual placement house."""
        for house in range(1, 13):
            lord = self._house_lord(house)
            if not lord or lord not in self.planets:
                continue
            pdata = self.planets[lord]
            if not isinstance(pdata, dict):
                continue
            placed_house = pdata.get("house", 0)
            placed_sign = pdata.get("sign", "")
            if placed_house:
                topics = HOUSE_TOPICS.get(house, [])
                placed_topics = HOUSE_TOPICS.get(placed_house, [])
                self._patterns.append(ChartPattern(
                    query=f"{house}th lord {lord} in {placed_house}th house {placed_sign} {topics[0] if topics else ''} {placed_topics[0] if placed_topics else ''}",
                    pattern_type="lord_placement",
                    houses=[house, placed_house], planets=[lord],
                    priority=1.4  # Lord placements are very important
                ))

    def _add_yogakaraka_patterns(self):
        """Yogakaraka planet's placement and aspects."""
        yk = YOGAKARAKA.get(self.lagna)
        if not yk or yk not in self.planets:
            return
        pdata = self.planets[yk]
        if not isinstance(pdata, dict):
            return
        house = pdata.get("house", 0)
        sign = pdata.get("sign", "")
        houses_ruled = self._planet_houses_ruled(yk)

        self._patterns.append(ChartPattern(
            query=f"yogakaraka {yk} in {sign} {house}th house {self.lagna} lagna effects",
            pattern_type="yogakaraka",
            houses=[house] + houses_ruled, planets=[yk],
            priority=2.0  # Highest priority
        ))

    def _add_rahu_ketu_patterns(self):
        """Rahu and Ketu house-specific patterns."""
        for node in ["Rahu", "Ketu"]:
            pdata = self.planets.get(node, {})
            if not isinstance(pdata, dict):
                continue
            house = pdata.get("house", 0)
            sign = pdata.get("sign", "")
            if house:
                topics = HOUSE_TOPICS.get(house, [])
                self._patterns.append(ChartPattern(
                    query=f"{node} in {house}th house {sign} {' '.join(topics[:3])}",
                    pattern_type="rahu_ketu",
                    houses=[house], planets=[node],
                    priority=1.6  # Nodes are very important
                ))

        # Axis pattern
        rahu_h = self.planets.get("Rahu", {}).get("house", 0)
        ketu_h = self.planets.get("Ketu", {}).get("house", 0)
        if rahu_h and ketu_h:
            self._patterns.append(ChartPattern(
                query=f"Rahu Ketu axis {rahu_h}th {ketu_h}th house karmic pattern",
                pattern_type="nodal_axis",
                houses=[rahu_h, ketu_h], planets=["Rahu", "Ketu"],
                priority=1.5
            ))

    def _add_combustion_patterns(self):
        """Planets combust (close to Sun)."""
        sun = self.planets.get("Sun", {})
        sun_long = sun.get("longitude", 0) if isinstance(sun, dict) else 0
        if not sun_long:
            return
        for pname, orb in COMBUSTION_ORBS.items():
            pdata = self.planets.get(pname, {})
            if not isinstance(pdata, dict):
                continue
            plong = pdata.get("longitude", 0)
            if not plong:
                continue
            dist = abs(plong - sun_long)
            if dist > 180:
                dist = 360 - dist
            if dist < orb:
                house = pdata.get("house", 0)
                self._patterns.append(ChartPattern(
                    query=f"{pname} combust Sun {dist:.0f} degrees effects weakened",
                    pattern_type="combustion",
                    houses=[house], planets=[pname, "Sun"],
                    priority=1.3
                ))

    def _add_retrograde_patterns(self):
        """Retrograde planets."""
        for pname, pdata in self.planets.items():
            if not isinstance(pdata, dict) or pname == "Lagna":
                continue
            if pdata.get("retrograde"):
                house = pdata.get("house", 0)
                sign = pdata.get("sign", "")
                self._patterns.append(ChartPattern(
                    query=f"{pname} retrograde in {house}th house {sign} effects delayed",
                    pattern_type="retrograde",
                    houses=[house], planets=[pname],
                    priority=1.1
                ))

    def _add_dasha_patterns(self):
        """Current dasha lords' interactions with chart."""
        for level, lord in [("Mahadasha", self.md_lord), ("Antardasha", self.ad_lord)]:
            if not lord:
                continue
            houses_ruled = self._planet_houses_ruled(lord)
            pdata = self.planets.get(lord, {})
            house = pdata.get("house", 0) if isinstance(pdata, dict) else 0

            self._patterns.append(ChartPattern(
                query=f"{lord} {level} lord in {house}th house ruling {houses_ruled} effects results timing",
                pattern_type="dasha",
                houses=houses_ruled + ([house] if house else []),
                planets=[lord],
                priority=1.8  # Dasha is very important
            ))

            # Dasha lord combination
            if self.md_lord and self.ad_lord and level == "Antardasha":
                self._patterns.append(ChartPattern(
                    query=f"{self.md_lord} Mahadasha {self.ad_lord} Antardasha effects events timing",
                    pattern_type="dasha_combination",
                    houses=houses_ruled, planets=[self.md_lord, self.ad_lord],
                    priority=1.9
                ))

    def _add_divisional_patterns(self):
        """D9 navamsa and D10 dashamsa positions for key planets."""
        d9 = self.chart.get("d9_positions", self.chart.get("navamsa", {}))
        if d9:
            for pname in ["Venus", "Jupiter", "Moon", "Sun"]:
                d9p = d9.get(pname, {})
                if isinstance(d9p, dict) and d9p.get("d9_sign"):
                    varg = "Vargottama" if d9p.get("is_vargottama") else ""
                    self._patterns.append(ChartPattern(
                        query=f"{pname} in navamsa D9 {d9p['d9_sign']} {varg} marriage spouse quality",
                        pattern_type="navamsa",
                        houses=[7, 5], planets=[pname],
                        priority=1.2
                    ))

    def _add_stellium_patterns(self):
        """3+ planets in one house."""
        house_planets = defaultdict(list)
        for pname, pdata in self.planets.items():
            if pname == "Lagna" or not isinstance(pdata, dict):
                continue
            h = pdata.get("house", 0)
            if h:
                house_planets[h].append(pname)

        for house, plist in house_planets.items():
            if len(plist) >= 3:
                topics = HOUSE_TOPICS.get(house, [])
                self._patterns.append(ChartPattern(
                    query=f"stellium {len(plist)} planets {' '.join(plist)} in {house}th house {self._house_sign(house)} {' '.join(topics[:2])}",
                    pattern_type="stellium",
                    houses=[house], planets=plist,
                    priority=1.7
                ))

    # ── DIVISIONAL CHARTS ──────────────────────────────────────────────

    def _add_d10_patterns(self):
        """D10 Dashamsa — career/profession analysis."""
        # Try to compute D10 if longitudes available
        for pname in ["Sun", "Saturn", "Mercury", "Jupiter", "Venus", "Mars", "Moon"]:
            pdata = self.planets.get(pname, {})
            if not isinstance(pdata, dict) or not pdata.get("longitude"):
                continue
            try:
                from divisional_charts import compute_d10_dashamsa
                d10 = compute_d10_dashamsa(pdata["longitude"])
                d10_sign = d10.get("d10_sign", "")
                d10_lord = d10.get("d10_lord", "")
                if d10_sign:
                    self._patterns.append(ChartPattern(
                        query=f"{pname} in Dashamsa D10 {d10_sign} lord {d10_lord} career profession",
                        pattern_type="dashamsa",
                        houses=[10], planets=[pname],
                        priority=1.3
                    ))
            except (ImportError, Exception):
                break  # If D10 not available, skip all

    def _add_d7_patterns(self):
        """D7 Saptamsa — children analysis."""
        for pname in ["Jupiter", "Venus", "Moon", "Sun"]:
            pdata = self.planets.get(pname, {})
            if not isinstance(pdata, dict) or not pdata.get("longitude"):
                continue
            try:
                from divisional_charts import compute_d7_saptamsa
                d7 = compute_d7_saptamsa(pdata["longitude"])
                d7_sign = d7.get("d7_sign", "")
                if d7_sign:
                    self._patterns.append(ChartPattern(
                        query=f"{pname} in Saptamsa D7 {d7_sign} children progeny fertility",
                        pattern_type="saptamsa",
                        houses=[5, 9], planets=[pname],
                        priority=1.1
                    ))
            except (ImportError, Exception):
                break

    # ── SPECIAL LAGNAS ────────────────────────────────────────────────

    def _add_special_lagna_patterns(self):
        """Arudha (AL), Upapada (UL), Hora (HL), Ghati (GL)."""
        sl = self.chart.get("special_lagnas", {})
        if not sl:
            return

        # Arudha Lagna — public image, how world sees you
        al = sl.get("arudha_lagna", {})
        if isinstance(al, dict) and al.get("sign"):
            self._patterns.append(ChartPattern(
                query=f"Arudha Lagna in {al['sign']} {al.get('house', '')}th house public image reputation",
                pattern_type="arudha_lagna",
                houses=[al.get("house", 0)], planets=[],
                priority=1.4
            ))

        # Upapada Lagna — spouse, marriage quality
        ul = sl.get("upapada_lagna", {})
        if isinstance(ul, dict) and ul.get("sign"):
            self._patterns.append(ChartPattern(
                query=f"Upapada Lagna in {ul['sign']} {ul.get('house', '')}th house spouse marriage quality",
                pattern_type="upapada_lagna",
                houses=[ul.get("house", 0), 7], planets=[],
                priority=1.4
            ))

        # Hora Lagna — wealth accumulation
        hl = sl.get("hora_lagna", {})
        if isinstance(hl, dict) and hl.get("sign"):
            self._patterns.append(ChartPattern(
                query=f"Hora Lagna in {hl['sign']} wealth accumulation financial status",
                pattern_type="hora_lagna",
                houses=[2, 11], planets=[],
                priority=1.2
            ))

        # Ghati Lagna — power, authority
        gl = sl.get("ghati_lagna", {})
        if isinstance(gl, dict) and gl.get("sign"):
            self._patterns.append(ChartPattern(
                query=f"Ghati Lagna in {gl['sign']} power authority fame influence",
                pattern_type="ghati_lagna",
                houses=[10, 1], planets=[],
                priority=1.2
            ))

    # ── JAIMINI SYSTEM ────────────────────────────────────────────────

    def _add_jaimini_patterns(self):
        """Jaimini Chara Karakas: AK, AmK, DK, PuK + Karakamsa."""
        karakas = self.chart.get("jaimini_karakas", {})
        if not karakas:
            return

        karaka_topics = {
            "Atmakaraka": ("soul purpose self identity", [1, 9], 2.0),
            "Amatyakaraka": ("career profession advisor minister", [10, 6], 1.8),
            "Bhratrukaraka": ("siblings courage effort", [3, 11], 1.0),
            "Matrukaraka": ("mother education property happiness", [4], 1.0),
            "Putrakaraka": ("children creativity intelligence", [5, 9], 1.2),
            "Gnatikaraka": ("enemies disease competition obstacles", [6, 8], 1.0),
            "Darakaraka": ("spouse marriage partnership", [7, 2], 1.5),
        }

        for karaka_name, (topics, houses, priority) in karaka_topics.items():
            k = karakas.get(karaka_name, karakas.get(karaka_name.lower(), {}))
            if not isinstance(k, dict):
                continue
            planet = k.get("planet", k.get("name", ""))
            sign = k.get("sign", "")
            house = k.get("house", 0)
            if planet:
                self._patterns.append(ChartPattern(
                    query=f"{karaka_name} {planet} in {sign} {house}th house {topics}",
                    pattern_type="jaimini_karaka",
                    houses=houses + ([house] if house else []),
                    planets=[planet],
                    priority=priority
                ))

        # Karakamsa — Atmakaraka in D9 = soul's deepest purpose
        ak_analysis = self.chart.get("atmakaraka_analysis", {})
        if isinstance(ak_analysis, dict):
            karakamsa = ak_analysis.get("karakamsa_sign", "")
            ak_planet = ak_analysis.get("planet", "")
            life_lesson = ak_analysis.get("life_lesson", "")
            if karakamsa:
                self._patterns.append(ChartPattern(
                    query=f"Karakamsa {ak_planet} in {karakamsa} navamsa soul purpose life lesson {life_lesson[:50] if life_lesson else ''}",
                    pattern_type="karakamsa",
                    houses=[1, 9, 10], planets=[ak_planet] if ak_planet else [],
                    priority=1.8
                ))

    # ── STRENGTH ANALYSIS ─────────────────────────────────────────────

    def _add_shadbala_patterns(self):
        """Shadbala — query for planets that are very strong or very weak."""
        shadbala = self.chart.get("shadbala_full", self.chart.get("shadbala", {}))
        if not shadbala:
            return

        planets_data = shadbala.get("planets", shadbala) if isinstance(shadbala, dict) else {}

        for pname, sb in planets_data.items():
            if pname in ("summary",):
                continue
            # Handle both detailed and simplified formats
            if isinstance(sb, dict):
                rupas = sb.get("total_rupas", 0)
                adequate = sb.get("is_adequate", True)
                category = sb.get("strength_category", "")
            elif isinstance(sb, (int, float)):
                rupas = sb / 20  # Simplified format
                adequate = rupas >= 5
                category = "strong" if rupas >= 7 else "weak" if rupas < 4 else "average"
            else:
                continue

            # Only query extremes (very strong or very weak)
            if category in ("very_strong", "excellent") or rupas >= 8:
                self._patterns.append(ChartPattern(
                    query=f"{pname} very strong Shadbala {rupas:.0f} rupas powerful effects amplified",
                    pattern_type="shadbala_strong",
                    houses=[], planets=[pname],
                    priority=1.3
                ))
            elif not adequate or category in ("weak", "very_weak") or rupas < 4:
                house = self.planets.get(pname, {}).get("house", 0) if isinstance(self.planets.get(pname), dict) else 0
                self._patterns.append(ChartPattern(
                    query=f"{pname} weak Shadbala inadequate {rupas:.0f} rupas weakened effects remedies",
                    pattern_type="shadbala_weak",
                    houses=[house], planets=[pname],
                    priority=1.4  # Weak planets need attention
                ))

    def _add_ashtakavarga_patterns(self):
        """Ashtakavarga — query for houses with very high or very low bindus."""
        av = self.chart.get("ashtakavarga_full", self.chart.get("ashtakavarga", {}))
        if not av:
            return

        sav = av.get("sarvashtakavarga", {})
        house_strength = av.get("house_strength", {})

        # If SAV not directly available, compute from BAV
        if not sav:
            bav = {k: v for k, v in av.items() if k not in ("summary", "sarvashtakavarga", "house_strength")}
            if bav:
                sav = {}
                for planet, scores in bav.items():
                    if isinstance(scores, dict):
                        for hkey, bindus in scores.items():
                            h = str(hkey).replace("house_", "")
                            sav[h] = sav.get(h, 0) + (bindus if isinstance(bindus, (int, float)) else 0)

        for h_str, bindus in sav.items():
            try:
                h = int(h_str)
            except (ValueError, TypeError):
                continue
            if not isinstance(bindus, (int, float)):
                continue

            topics = HOUSE_TOPICS.get(h, [])
            if bindus >= 30:
                self._patterns.append(ChartPattern(
                    query=f"{h}th house excellent ashtakavarga {bindus} bindus strong results {' '.join(topics[:2])}",
                    pattern_type="ashtakavarga_strong",
                    houses=[h], planets=[],
                    priority=1.2
                ))
            elif bindus < 22:
                self._patterns.append(ChartPattern(
                    query=f"{h}th house weak ashtakavarga {bindus} bindus challenges difficulties {' '.join(topics[:2])}",
                    pattern_type="ashtakavarga_weak",
                    houses=[h], planets=[],
                    priority=1.3
                ))

    # ── TIMING ────────────────────────────────────────────────────────

    def _add_sade_sati_patterns(self):
        """Sade-Sati and Small Panoti patterns."""
        sade_sati = self.chart.get("sade_sati", {})
        if isinstance(sade_sati, dict) and sade_sati.get("is_active"):
            phase = sade_sati.get("phase", "")
            self._patterns.append(ChartPattern(
                query=f"Sade Sati {phase} phase Saturn transit Moon effects challenges remedies",
                pattern_type="sade_sati",
                houses=[1, 12, 2], planets=["Saturn", "Moon"],
                priority=1.6
            ))

        small_panoti = self.chart.get("small_panoti", {})
        if isinstance(small_panoti, dict) and small_panoti.get("is_active"):
            panoti_type = small_panoti.get("type", "")
            self._patterns.append(ChartPattern(
                query=f"Small Panoti {panoti_type} Saturn transit effects health obstacles",
                pattern_type="small_panoti",
                houses=[4, 8], planets=["Saturn"],
                priority=1.4
            ))

    # ── D5 / D6 DIVISIONAL CHARTS ──────────────────────────────────────

    def _add_d5_d6_patterns(self):
        """D5 Panchamsa (spiritual power, authority) and D6 Shashtamsa (health, disease)."""
        for pname, pdata in self.planets.items():
            if pname == "Lagna" or not isinstance(pdata, dict):
                continue
            longitude = pdata.get("longitude", 0)
            if not longitude:
                continue
            degree_in_sign = longitude % 30

            # D5 Panchamsa: 5 divisions × 6° each
            d5_num = int(degree_in_sign / 6) + 1
            # Odd signs: Aries, Leo, Sagittarius, Gemini, Libra, Aquarius
            # Even signs: Taurus, Virgo, Capricorn, Cancer, Scorpio, Pisces
            sign_idx = int(longitude) // 30
            if sign_idx % 2 == 0:  # Odd sign
                d5_signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo"]
            else:  # Even sign
                d5_signs = ["Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius"]
            d5_sign = d5_signs[min(d5_num - 1, len(d5_signs) - 1)]

            if pname in ("Sun", "Jupiter", "Ketu", "Moon"):
                self._patterns.append(ChartPattern(
                    query=f"{pname} in Panchamsa D5 {d5_sign} spiritual power authority siddhis",
                    pattern_type="panchamsa",
                    houses=[5, 9], planets=[pname],
                    priority=0.9
                ))

            # D6 Shashtamsa: 6 divisions × 5° each
            d6_num = int(degree_in_sign / 5) + 1
            if sign_idx % 2 == 0:  # Odd sign
                d6_signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo"]
            else:  # Even sign
                d6_signs = ["Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
            d6_sign = d6_signs[min(d6_num - 1, len(d6_signs) - 1)]

            if pname in ("Sun", "Moon", "Mars", "Saturn"):
                self._patterns.append(ChartPattern(
                    query=f"{pname} in Shashtamsa D6 {d6_sign} health disease body vulnerability",
                    pattern_type="shashtamsa",
                    houses=[6, 8, 1], planets=[pname],
                    priority=1.0
                ))

    # ── PVR ADVANCED TECHNIQUES ─────────────────────────────────────────

    def _add_argala_patterns(self):
        """Argala (planetary intervention) on key houses — PVR's advanced technique.
        Argala houses: 2nd, 4th, 11th from reference = support. 3rd = obstruction (virodhargala).
        """
        for key_house in [1, 7, 10]:  # Self, marriage, career
            argala_houses = {
                "support_2nd": ((key_house + 0) % 12) + 1,
                "support_4th": ((key_house + 2) % 12) + 1,
                "support_11th": ((key_house + 9) % 12) + 1,
                "obstruct_3rd": ((key_house + 1) % 12) + 1,
            }
            support_planets = []
            obstruct_planets = []
            for label, h in argala_houses.items():
                for pname, pdata in self.planets.items():
                    if pname == "Lagna" or not isinstance(pdata, dict):
                        continue
                    if pdata.get("house") == h:
                        if "obstruct" in label:
                            obstruct_planets.append(pname)
                        else:
                            support_planets.append(pname)

            if support_planets or obstruct_planets:
                topics = HOUSE_TOPICS.get(key_house, [])
                s_str = " ".join(support_planets) if support_planets else "none"
                o_str = " ".join(obstruct_planets) if obstruct_planets else "none"
                self._patterns.append(ChartPattern(
                    query=f"argala on {key_house}th house support {s_str} obstruction {o_str} {topics[0] if topics else ''}",
                    pattern_type="argala",
                    houses=[key_house], planets=support_planets + obstruct_planets,
                    priority=1.3
                ))

    def _add_badhaka_patterns(self):
        """Badhaka (obstruction) lord — PVR emphasizes this heavily.
        Movable lagna: 11th lord. Fixed: 9th lord. Dual: 7th lord.
        """
        lagna_type = {
            "Aries": "movable", "Cancer": "movable", "Libra": "movable", "Capricorn": "movable",
            "Taurus": "fixed", "Leo": "fixed", "Scorpio": "fixed", "Aquarius": "fixed",
            "Gemini": "dual", "Virgo": "dual", "Sagittarius": "dual", "Pisces": "dual",
        }
        badhaka_house = {"movable": 11, "fixed": 9, "dual": 7}
        lt = lagna_type.get(self.lagna, "movable")
        bh = badhaka_house[lt]
        badhakesh = self._house_lord(bh)
        if badhakesh and badhakesh in self.planets:
            bd = self.planets[badhakesh]
            if isinstance(bd, dict):
                placed_house = bd.get("house", 0)
                self._patterns.append(ChartPattern(
                    query=f"badhaka lord {badhakesh} {bh}th house lord in {placed_house}th house obstruction {self.lagna} lagna",
                    pattern_type="badhaka",
                    houses=[bh, placed_house], planets=[badhakesh],
                    priority=1.5
                ))

    def _add_arudha_pada_patterns(self):
        """Arudha padas for key houses: A7 (marriage image), A10 (career image)."""
        for house, topic in [(7, "marriage spouse"), (10, "career profession")]:
            lord = self._house_lord(house)
            if not lord or lord not in self.planets:
                continue
            ld = self.planets[lord]
            if not isinstance(ld, dict):
                continue
            lord_house = ld.get("house", 0)
            if not lord_house:
                continue
            # Arudha = count same distance from lord's house as lord is from own house
            dist = ((lord_house - house) % 12)
            arudha_house = ((lord_house + dist - 1) % 12) + 1
            # Exception: if arudha falls in own house or 7th, shift to 10th from house
            if arudha_house == house or arudha_house == ((house + 5) % 12) + 1:
                arudha_house = ((house + 9) % 12) + 1

            self._patterns.append(ChartPattern(
                query=f"arudha pada A{house} in {arudha_house}th house {self._house_sign(arudha_house)} {topic} perception image",
                pattern_type="arudha_pada",
                houses=[house, arudha_house], planets=[lord],
                priority=1.3
            ))

    def _add_dasha_lagna_patterns(self):
        """Dasha lagna — PVR: the sign containing MD lord becomes temporary ascendant."""
        if not self.md_lord or self.md_lord not in self.planets:
            return
        md_data = self.planets[self.md_lord]
        if not isinstance(md_data, dict):
            return
        md_sign = md_data.get("sign", "")
        md_house = md_data.get("house", 0)
        if md_sign:
            self._patterns.append(ChartPattern(
                query=f"dasha lagna {md_sign} temporary ascendant {self.md_lord} Mahadasha lord {md_house}th house",
                pattern_type="dasha_lagna",
                houses=[md_house], planets=[self.md_lord],
                priority=1.5
            ))

    def _add_nakshatra_dasha_patterns(self):
        """Nakshatra lord of key planets — drives dasha signification."""
        for pname in [self.md_lord, self.ad_lord]:
            if not pname or pname not in self.planets:
                continue
            pdata = self.planets[pname]
            if not isinstance(pdata, dict):
                continue
            nak = pdata.get("nakshatra", "")
            if nak:
                self._patterns.append(ChartPattern(
                    query=f"{pname} in {nak} nakshatra dasha lord activation signification",
                    pattern_type="nakshatra_dasha",
                    houses=[], planets=[pname],
                    priority=1.4
                ))

    # ── PHASE 2: QUERY ────────────────────────────────────────────────────

    def compute(self):
        """Decompose chart and batch-query knowledge base in ONE pass.

        Architecture:
        1. Decompose → 70+ patterns (query strings)
        2. Batch encode ALL queries in ONE model.encode() call (~1s for 70 vectors)
        3. Batch query Qdrant with ALL vectors at once (2 calls: rules + chunks)
        4. Map results back to patterns
        """
        import time
        start = time.time()
        self.decompose()

        try:
            from qdrant_rag import _get_embedder, _get_qdrant
            from qdrant_client.models import QueryRequest

            embedder = _get_embedder()
            client = _get_qdrant()

            if not embedder or not client:
                logger.warning("ChartSpectrum: embedder or Qdrant not available")
                self._computed = True
                return
        except Exception as e:
            logger.warning(f"ChartSpectrum: setup failed: {e}")
            self._computed = True
            return

        total = len(self._patterns)
        queries = [p.query for p in self._patterns]

        # STEP 1: Batch encode ALL queries at once (~1 second)
        t1 = time.time()
        vectors = embedder.encode(queries, show_progress_bar=False, batch_size=64)
        t2 = time.time()
        logger.info(f"ChartSpectrum: encoded {total} queries in {t2-t1:.1f}s")

        # STEP 2: Batch query Qdrant — rules collection
        try:
            batch_requests = [
                QueryRequest(query=vec.tolist(), limit=3, score_threshold=0.3, with_payload=True)
                for vec in vectors
            ]
            rules_results = client.query_batch_points(
                collection_name="jyotish_rules",
                requests=batch_requests,
            )
            t3 = time.time()
            logger.info(f"ChartSpectrum: rules batch query in {t3-t2:.1f}s")

            for i, (pattern, result) in enumerate(zip(self._patterns, rules_results)):
                for point in result.points:
                    p = point.payload
                    if not p:
                        continue
                    self._spectrum.append(SpectrumEntry(
                        text=p.get("text", ""),
                        score=point.score * pattern.priority,
                        pattern=pattern.query,
                        pattern_type=pattern.pattern_type,
                        source=p.get("source", ""),
                        houses_involved=pattern.houses,
                        planets_involved=pattern.planets,
                        topics=self._houses_to_topics(pattern.houses),
                    ))
        except Exception as e:
            logger.warning(f"ChartSpectrum: rules batch failed: {e}")

        # STEP 3: Batch query Qdrant — chunks collection
        try:
            chunk_requests = [
                QueryRequest(query=vec.tolist(), limit=2, score_threshold=0.35, with_payload=True)
                for vec in vectors
            ]
            chunks_results = client.query_batch_points(
                collection_name="jyotish_chunks",
                requests=chunk_requests,
            )
            t4 = time.time()
            logger.info(f"ChartSpectrum: chunks batch query in {t4-t3:.1f}s")

            for i, (pattern, result) in enumerate(zip(self._patterns, chunks_results)):
                for point in result.points:
                    p = point.payload
                    if not p:
                        continue
                    self._spectrum.append(SpectrumEntry(
                        text=p.get("text", ""),
                        score=point.score * pattern.priority,
                        pattern=pattern.query,
                        pattern_type=pattern.pattern_type,
                        source=p.get("doc_id", p.get("source", "")),
                        houses_involved=pattern.houses,
                        planets_involved=pattern.planets,
                        topics=self._houses_to_topics(pattern.houses),
                    ))
        except Exception as e:
            logger.warning(f"ChartSpectrum: chunks batch failed: {e}")

        # STEP 4: Deduplicate
        self._deduplicate()
        self._computed = True
        elapsed = time.time() - start
        logger.info(f"ChartSpectrum: {total} patterns → {len(self._spectrum)} entries in {elapsed:.1f}s")
        logger.info(f"ChartSpectrum: collected {len(self._spectrum)} unique knowledge entries")

    def _houses_to_topics(self, houses: List[int]) -> List[str]:
        topics = set()
        for h in houses:
            topics.update(HOUSE_TOPICS.get(h, []))
        return list(topics)

    def _deduplicate(self):
        """Remove duplicate texts, keeping highest score."""
        seen: Dict[str, SpectrumEntry] = {}
        for entry in self._spectrum:
            key = entry.text[:100].lower().strip()
            if key not in seen or entry.score > seen[key].score:
                seen[key] = entry
        self._spectrum = sorted(seen.values(), key=lambda e: -e.score)

    # ── PHASE 3: WEIGHTED REASONING FILTER ──────────────────────────────

    # Topic-Pattern Weight Matrix: which pattern types matter most for each topic
    # Higher weight = more important for this topic's prediction
    TOPIC_PATTERN_WEIGHTS = {
        "career": {
            "yogakaraka": 3.0, "dashamsa": 2.5, "lord_placement": 2.0, "dasha": 2.0,
            "dasha_combination": 2.0, "ghati_lagna": 1.8, "arudha_pada": 1.8,
            "ashtakavarga_strong": 1.5, "ashtakavarga_weak": 1.5, "badhaka": 1.5,
            "conjunction": 1.3, "stellium": 1.3, "aspect": 1.2, "dasha_lagna": 1.5,
            "shadbala_strong": 1.2, "shadbala_weak": 1.3, "rahu_ketu": 1.2,
            "planet_house": 1.0, "retrograde": 1.0, "combustion": 1.0,
            "jaimini_karaka": 1.5, "karakamsa": 1.3, "argala": 1.2,
        },
        "marriage": {
            "upapada_lagna": 3.0, "navamsa": 2.5, "lord_placement": 2.0,
            "jaimini_karaka": 2.0, "conjunction": 1.8, "yogakaraka": 1.5,
            "dasha": 1.8, "dasha_combination": 1.8, "arudha_pada": 1.8,
            "stellium": 1.5, "aspect": 1.3, "rahu_ketu": 1.2,
            "saptamsa": 1.0, "planet_house": 1.0, "badhaka": 1.3,
        },
        "children": {
            "saptamsa": 3.0, "lord_placement": 2.0, "jaimini_karaka": 2.0,
            "conjunction": 1.5, "dasha": 1.5, "navamsa": 1.3,
            "aspect": 1.2, "planet_house": 1.0, "yogakaraka": 1.2,
        },
        "health": {
            "shashtamsa": 3.0, "shadbala_weak": 2.5, "combustion": 2.0,
            "ashtakavarga_weak": 2.0, "lord_placement": 1.8, "sade_sati": 2.0,
            "small_panoti": 2.0, "retrograde": 1.5, "conjunction": 1.3,
            "badhaka": 1.5, "planet_house": 1.0,
        },
        "education": {
            "lord_placement": 2.0, "dasha": 2.0, "conjunction": 1.8,
            "rahu_ketu": 1.5, "yogakaraka": 1.5, "aspect": 1.3,
            "planet_house": 1.2, "nakshatra_dasha": 1.2, "stellium": 1.3,
        },
        "wealth": {
            "hora_lagna": 3.0, "yogakaraka": 2.5, "lord_placement": 2.0,
            "dasha": 2.0, "ashtakavarga_strong": 2.0, "ashtakavarga_weak": 1.8,
            "conjunction": 1.5, "aspect": 1.3, "dasha_combination": 1.5,
            "argala": 1.3, "planet_house": 1.0,
        },
        "spiritual": {
            "panchamsa": 3.0, "karakamsa": 2.5, "rahu_ketu": 2.0,
            "nodal_axis": 2.0, "lord_placement": 1.5, "jaimini_karaka": 1.5,
            "dasha": 1.3, "planet_house": 1.0,
        },
    }

    def filter_by_topic(self, topic: str, top_k: int = 10) -> List[SpectrumEntry]:
        """Filter spectrum using weighted reasoning matrix.

        Each pattern type has a different importance weight per topic.
        E.g., for career: dashamsa(2.5x) > lord_placement(2.0x) > planet_house(1.0x)
        E.g., for health: shashtamsa(3.0x) > shadbala_weak(2.5x) > combustion(2.0x)

        Combined score = semantic_score × pattern_weight × dasha_boost × topic_relevance
        """
        if not self._computed:
            self.compute()

        topic_key = topic.lower().replace("_peak", "").replace("_accumulation", "").replace(
            "_building", "").replace("_welfare", "").replace("_preparation", "").replace(
            "_development", "").replace("_growth", "")
        topic_lower = topic_key.split("_")[0] if "_" in topic_key else topic_key

        weights = self.TOPIC_PATTERN_WEIGHTS.get(topic_lower, self.TOPIC_PATTERN_WEIGHTS.get("career", {}))

        matches = []
        for entry in self._spectrum:
            # 1. Pattern type weight (the key differentiator)
            pattern_weight = weights.get(entry.pattern_type, 0.5)

            # 2. Topic house relevance
            topic_houses_map = {
                "career": {10, 6, 2, 11}, "marriage": {7, 2, 11}, "wealth": {2, 11, 5, 9},
                "children": {5, 9}, "health": {1, 6, 8}, "education": {4, 5, 9},
                "spiritual": {9, 12}, "personality": {1, 5},
            }
            target_houses = topic_houses_map.get(topic_lower, {10})
            house_relevance = 1.5 if any(h in target_houses for h in entry.houses_involved) else 0.8

            # 3. Dasha lord boost
            dasha_boost = 1.0
            text_lower = entry.text.lower()
            if self.md_lord and self.md_lord.lower() in text_lower:
                dasha_boost += 0.4
            if self.ad_lord and self.ad_lord.lower() in text_lower:
                dasha_boost += 0.3

            # 4. Topic keyword in text
            keyword_boost = 1.3 if topic_lower in text_lower else 1.0

            # Combined weighted score
            final_score = entry.score * pattern_weight * house_relevance * dasha_boost * keyword_boost

            if final_score > 0.3:
                matches.append((entry, final_score))

        matches.sort(key=lambda x: -x[1])

        # Return with updated scores for downstream use
        result = []
        for entry, weighted_score in matches[:top_k]:
            entry.score = weighted_score
            result.append(entry)
        return result

    def filter_by_house(self, house: int, top_k: int = 10) -> List[SpectrumEntry]:
        """Filter spectrum for a specific house."""
        if not self._computed:
            self.compute()
        matches = [e for e in self._spectrum if house in e.houses_involved]
        return sorted(matches, key=lambda e: -e.score)[:top_k]

    def filter_by_planet(self, planet: str, top_k: int = 10) -> List[SpectrumEntry]:
        """Filter spectrum for a specific planet."""
        if not self._computed:
            self.compute()
        matches = [e for e in self._spectrum if planet in e.planets_involved]
        return sorted(matches, key=lambda e: -e.score)[:top_k]

    def get_pattern_summary(self) -> Dict:
        """Summary of what patterns were analyzed."""
        if not self._computed:
            return {"status": "not computed"}
        by_type = defaultdict(int)
        for p in self._patterns:
            by_type[p.pattern_type] += 1
        return {
            "total_patterns": len(self._patterns),
            "total_knowledge_entries": len(self._spectrum),
            "patterns_by_type": dict(by_type),
        }

    def format_for_llm(self, topic: str, max_tokens: int = 2000) -> str:
        """Format filtered spectrum as a knowledge block for LLM prompt."""
        entries = self.filter_by_topic(topic, top_k=15)
        if not entries:
            return ""

        lines = [f"=== DEEP CHART ANALYSIS: {len(entries)} findings from 186 classical texts ==="]

        # Group by pattern type for readability
        by_type = defaultdict(list)
        for e in entries:
            by_type[e.pattern_type].append(e)

        type_labels = {
            "yogakaraka": "YOGAKARAKA",
            "dasha": "DASHA ACTIVATION",
            "dasha_combination": "DASHA COMBINATION",
            "conjunction": "CONJUNCTIONS",
            "aspect": "ASPECTS",
            "lord_placement": "HOUSE LORD PLACEMENTS",
            "planet_house": "PLANET IN HOUSE",
            "planet_sign": "PLANET IN SIGN",
            "rahu_ketu": "RAHU/KETU INFLUENCE",
            "nodal_axis": "KARMIC AXIS",
            "combustion": "COMBUSTION",
            "retrograde": "RETROGRADE EFFECTS",
            "stellium": "STELLIUM",
            "navamsa": "NAVAMSA (D9)",
        }

        # Priority ordering: yogakaraka > dasha > conjunction > aspect > lord > rest
        type_order = ["yogakaraka", "dasha", "dasha_combination", "conjunction",
                      "stellium", "rahu_ketu", "nodal_axis", "aspect", "lord_placement",
                      "combustion", "retrograde", "planet_house", "planet_sign",
                      "navamsa", "aspect_house", "planet_nakshatra"]

        for ptype in type_order:
            type_entries = by_type.get(ptype, [])
            if not type_entries:
                continue
            label = type_labels.get(ptype, ptype.upper())
            lines.append(f"\n[{label}]")
            for e in type_entries[:3]:
                lines.append(f"  Pattern: {e.pattern}")
                lines.append(f"  Finding: {e.text[:300]}")
                if e.source:
                    lines.append(f"  Source: {e.source}")

        result = "\n".join(lines)
        # Token budget
        if len(result) > max_tokens * 4:
            result = result[:max_tokens * 4] + "\n... (spectrum truncated)"
        return result


# ── Singleton cache (per chart) ───────────────────────────────────────────

_cache: Dict[str, ChartSpectrum] = {}

def get_chart_spectrum(chart: dict) -> ChartSpectrum:
    """Get or compute spectrum for a chart. Cached by lagna + planet positions."""
    # Simple cache key from lagna + planet positions
    planets = chart.get("planets", {})
    key_parts = [chart.get("lagna", "")]
    for p in sorted(planets.keys()):
        d = planets[p]
        if isinstance(d, dict):
            key_parts.append(f"{p}{d.get('house', 0)}")
    cache_key = "_".join(key_parts)

    if cache_key not in _cache:
        spectrum = ChartSpectrum(chart)
        spectrum.compute()
        _cache[cache_key] = spectrum
    return _cache[cache_key]
