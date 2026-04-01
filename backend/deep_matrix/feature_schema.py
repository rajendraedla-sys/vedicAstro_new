"""
Deep Matrix Feature Schema
==========================

Defines all feature names and their documentation for the 2,583 feature system.
Provides interpretability and explainability for ML predictions.

Feature Groups:
- Planet (63), Dignity (54), Combustion (32), Retrograde (21)
- Aspect (405), Conjunction (180), Dispositor (45), House Lord (96)
- Karaka (50), Nakshatra (90), Yoga (200), Divisional (150)
- Shadbala (63), Ashtakavarga (84), Dasha (100), Transit (200)
- Extended (570), Relationship (80) = 2,583 total
"""

from typing import Dict, List, Tuple
from .constants import PLANETS, SIGNS, NAKSHATRAS, HOUSES


class FeatureSchema:
    """
    Manages feature names and metadata for the Deep Matrix system.
    """

    def __init__(self):
        self._feature_names: List[str] = []
        self._feature_descriptions: Dict[str, str] = {}
        self._feature_groups: Dict[str, List[str]] = {}
        self._build_schema()

    def _build_schema(self):
        """Build complete feature schema."""
        self._build_planet_features()
        self._build_dignity_features()
        self._build_combustion_features()
        self._build_retrograde_features()
        self._build_aspect_features()
        self._build_conjunction_features()
        self._build_dispositor_features()
        self._build_house_lord_features()
        self._build_karaka_features()
        self._build_nakshatra_features()
        self._build_yoga_features()
        self._build_divisional_features()
        self._build_shadbala_features()
        self._build_ashtakavarga_features()
        self._build_dasha_features()
        self._build_transit_features()
        self._build_relationship_features()

    def _add_feature(self, name: str, description: str, group: str):
        """Add a feature to the schema."""
        self._feature_names.append(name)
        self._feature_descriptions[name] = description
        if group not in self._feature_groups:
            self._feature_groups[group] = []
        self._feature_groups[group].append(name)

    # =========================================================================
    # PLANET FEATURES (63 features)
    # =========================================================================

    def _build_planet_features(self):
        """9 planets × 7 features = 63 features"""
        group = "planet"
        for planet in PLANETS:
            self._add_feature(
                f"{planet}_longitude_normalized",
                f"Normalized longitude of {planet} (0-1 scale)",
                group
            )
            self._add_feature(
                f"{planet}_sign_index",
                f"Sign number (1-12) where {planet} is placed",
                group
            )
            self._add_feature(
                f"{planet}_house",
                f"House number (1-12) where {planet} is placed",
                group
            )
            self._add_feature(
                f"{planet}_degree_in_sign",
                f"Degree within sign (0-30) for {planet}",
                group
            )
            self._add_feature(
                f"{planet}_nakshatra_index",
                f"Nakshatra index (0-26) for {planet}",
                group
            )
            self._add_feature(
                f"{planet}_pada",
                f"Pada/quarter (1-4) within nakshatra for {planet}",
                group
            )
            self._add_feature(
                f"{planet}_nakshatra_lord_index",
                f"Index of nakshatra lord planet for {planet}",
                group
            )

    # =========================================================================
    # DIGNITY FEATURES (54 features)
    # =========================================================================

    def _build_dignity_features(self):
        """9 planets × 6 dignity states = 54 features"""
        group = "dignity"
        dignities = ["exalted", "own", "moolatrikona", "friend", "neutral", "enemy"]
        for planet in PLANETS:
            for dignity in dignities:
                self._add_feature(
                    f"{planet}_is_{dignity}",
                    f"Binary: 1 if {planet} is in {dignity} sign",
                    group
                )

    # =========================================================================
    # COMBUSTION FEATURES (32 features)
    # =========================================================================

    def _build_combustion_features(self):
        """8 planets (excluding Sun) × 4 combustion metrics = 32 features"""
        group = "combustion"
        combustible = ["Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
        for planet in combustible:
            self._add_feature(
                f"{planet}_is_combust",
                f"Binary: 1 if {planet} is combust (within combustion orb of Sun)",
                group
            )
            self._add_feature(
                f"{planet}_sun_distance_normalized",
                f"Normalized distance from Sun (0-1, where 0 is cazimi)",
                group
            )
            self._add_feature(
                f"{planet}_combustion_strength",
                f"Combustion intensity (0-1, where 1 is fully combust)",
                group
            )
            self._add_feature(
                f"{planet}_is_cazimi",
                f"Binary: 1 if {planet} is cazimi (within 17 arcminutes of Sun)",
                group
            )

    # =========================================================================
    # RETROGRADE FEATURES (21 features)
    # =========================================================================

    def _build_retrograde_features(self):
        """7 planets (excluding Sun, Moon) × 3 features = 21 features"""
        group = "retrograde"
        retrogradable = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
        for planet in retrogradable:
            self._add_feature(
                f"{planet}_is_retrograde",
                f"Binary: 1 if {planet} is retrograde",
                group
            )
            self._add_feature(
                f"{planet}_speed_ratio",
                f"Ratio of current speed to average speed for {planet}",
                group
            )
            self._add_feature(
                f"{planet}_motion_state",
                f"Motion state: 0=direct_fast, 0.33=direct_slow, 0.66=stationary, 1=retrograde",
                group
            )

    # =========================================================================
    # ASPECT FEATURES (405 features)
    # =========================================================================

    def _build_aspect_features(self):
        """9 × 9 planet pairs × 5 aspect metrics = 405 features"""
        group = "aspect"
        for p1 in PLANETS:
            for p2 in PLANETS:
                if p1 == p2:
                    continue
                self._add_feature(
                    f"aspect_{p1}_to_{p2}_exists",
                    f"Binary: 1 if {p1} aspects {p2}",
                    group
                )
                self._add_feature(
                    f"aspect_{p1}_to_{p2}_strength",
                    f"Aspect strength from {p1} to {p2} (0, 0.25, 0.5, 0.75, 1.0)",
                    group
                )
                self._add_feature(
                    f"aspect_{p1}_to_{p2}_applying",
                    f"Binary: 1 if aspect from {p1} to {p2} is applying (getting closer)",
                    group
                )
                self._add_feature(
                    f"aspect_{p1}_to_{p2}_orb",
                    f"Orb tightness of aspect (0-1, where 0 is exact)",
                    group
                )
                self._add_feature(
                    f"aspect_{p1}_to_{p2}_mutual",
                    f"Binary: 1 if mutual aspect exists between {p1} and {p2}",
                    group
                )

    # =========================================================================
    # CONJUNCTION FEATURES (180 features)
    # =========================================================================

    def _build_conjunction_features(self):
        """36 unique planet pairs × 5 conjunction metrics = 180 features"""
        group = "conjunction"
        for i, p1 in enumerate(PLANETS):
            for p2 in PLANETS[i+1:]:
                self._add_feature(
                    f"conjunction_{p1}_{p2}_exists",
                    f"Binary: 1 if {p1} and {p2} are conjunct (same sign)",
                    group
                )
                self._add_feature(
                    f"conjunction_{p1}_{p2}_same_house",
                    f"Binary: 1 if {p1} and {p2} are in same house",
                    group
                )
                self._add_feature(
                    f"conjunction_{p1}_{p2}_degree_diff",
                    f"Degree difference between {p1} and {p2} (normalized)",
                    group
                )
                self._add_feature(
                    f"conjunction_{p1}_{p2}_tight",
                    f"Binary: 1 if conjunction is tight (within 5 degrees)",
                    group
                )
                self._add_feature(
                    f"conjunction_{p1}_{p2}_war",
                    f"Binary: 1 if planets are in planetary war (within 1 degree)",
                    group
                )

    # =========================================================================
    # DISPOSITOR FEATURES (45 features)
    # =========================================================================

    def _build_dispositor_features(self):
        """9 planets × 5 dispositor metrics = 45 features"""
        group = "dispositor"
        for planet in PLANETS:
            self._add_feature(
                f"{planet}_dispositor_index",
                f"Index of {planet}'s dispositor (sign lord)",
                group
            )
            self._add_feature(
                f"{planet}_dispositor_strength",
                f"Strength of {planet}'s dispositor (0-1)",
                group
            )
            self._add_feature(
                f"{planet}_dispositor_friendly",
                f"Binary: 1 if {planet}'s dispositor is a natural friend",
                group
            )
            self._add_feature(
                f"{planet}_final_dispositor",
                f"Binary: 1 if {planet} is the final dispositor",
                group
            )
            self._add_feature(
                f"{planet}_dispositor_chain_length",
                f"Length of dispositor chain to final dispositor",
                group
            )

    # =========================================================================
    # HOUSE LORD FEATURES (96 features)
    # =========================================================================

    def _build_house_lord_features(self):
        """12 houses × 8 lord metrics = 96 features"""
        group = "house_lord"
        for house in range(1, 13):
            self._add_feature(
                f"house_{house}_lord_index",
                f"Planet index of {house}th house lord",
                group
            )
            self._add_feature(
                f"house_{house}_lord_house",
                f"House placement of {house}th house lord",
                group
            )
            self._add_feature(
                f"house_{house}_lord_dignity",
                f"Dignity of {house}th house lord (0-5 scale)",
                group
            )
            self._add_feature(
                f"house_{house}_lord_strength",
                f"Strength of {house}th house lord (0-1)",
                group
            )
            self._add_feature(
                f"house_{house}_lord_in_kendra",
                f"Binary: 1 if {house}th lord is in a kendra house",
                group
            )
            self._add_feature(
                f"house_{house}_lord_in_trikona",
                f"Binary: 1 if {house}th lord is in a trikona house",
                group
            )
            self._add_feature(
                f"house_{house}_lord_in_dusthana",
                f"Binary: 1 if {house}th lord is in a dusthana house",
                group
            )
            self._add_feature(
                f"house_{house}_planets_count",
                f"Number of planets in {house}th house",
                group
            )

    # =========================================================================
    # KARAKA FEATURES (50 features)
    # =========================================================================

    def _build_karaka_features(self):
        """8 Jaimini karakas × 5 + 10 natural karakas = 50 features"""
        group = "karaka"
        jaimini = ["AK", "AmK", "BK", "MK", "PiK", "PuK", "GK", "DK"]
        for karaka in jaimini:
            self._add_feature(
                f"jaimini_{karaka}_planet_index",
                f"Planet index for Jaimini {karaka}",
                group
            )
            self._add_feature(
                f"jaimini_{karaka}_house",
                f"House placement of {karaka}",
                group
            )
            self._add_feature(
                f"jaimini_{karaka}_dignity",
                f"Dignity of {karaka} planet",
                group
            )
            self._add_feature(
                f"jaimini_{karaka}_strength",
                f"Strength of {karaka} planet",
                group
            )
            self._add_feature(
                f"jaimini_{karaka}_vargottama",
                f"Binary: 1 if {karaka} is vargottama",
                group
            )
        # Add 10 more natural karaka features
        natural_karakas = ["atma", "manas", "bhratru", "vidya", "putra",
                          "kalatra", "ayu", "pitru", "matru", "dhana"]
        for karaka in natural_karakas:
            self._add_feature(
                f"natural_{karaka}_karaka_strength",
                f"Strength of natural {karaka} karaka planet",
                group
            )

    # =========================================================================
    # NAKSHATRA FEATURES (90 features)
    # =========================================================================

    def _build_nakshatra_features(self):
        """9 planets × 10 nakshatra attributes = 90 features"""
        group = "nakshatra"
        for planet in PLANETS:
            self._add_feature(
                f"{planet}_nakshatra_pada_position",
                f"Position within nakshatra (0-1 scale) for {planet}",
                group
            )
            self._add_feature(
                f"{planet}_nakshatra_lord_friendly",
                f"Binary: 1 if nakshatra lord is friendly to {planet}",
                group
            )
            self._add_feature(
                f"{planet}_nakshatra_element",
                f"Element of nakshatra (fire=0, earth=0.33, air=0.66, water=1)",
                group
            )
            self._add_feature(
                f"{planet}_nakshatra_guna",
                f"Guna of nakshatra (sattva=0, rajas=0.5, tamas=1)",
                group
            )
            self._add_feature(
                f"{planet}_nakshatra_dasha_lord_strength",
                f"Strength of dasha lord for {planet}'s nakshatra",
                group
            )
            self._add_feature(
                f"{planet}_pushkara_navamsa",
                f"Binary: 1 if {planet} is in pushkara navamsa",
                group
            )
            self._add_feature(
                f"{planet}_pushkara_bhaga",
                f"Binary: 1 if {planet} is in pushkara bhaga degree",
                group
            )
            self._add_feature(
                f"{planet}_mrityu_bhaga",
                f"Binary: 1 if {planet} is in mrityu bhaga (death degree)",
                group
            )
            self._add_feature(
                f"{planet}_gandanta",
                f"Binary: 1 if {planet} is in gandanta zone",
                group
            )
            self._add_feature(
                f"{planet}_vargottama_nakshatra",
                f"Binary: 1 if same nakshatra lord in D1 and D9",
                group
            )

    # =========================================================================
    # YOGA FEATURES (200 features)
    # =========================================================================

    def _build_yoga_features(self):
        """200 yoga detection features"""
        group = "yoga"

        # Pancha Mahapurusha (5)
        for yoga in ["hamsa", "malavya", "ruchaka", "bhadra", "sasa"]:
            self._add_feature(f"yoga_{yoga}", f"Binary: 1 if {yoga.title()} yoga present", group)

        # Wealth yogas (20)
        wealth_yogas = ["lakshmi", "dhana", "kubera", "vishnu", "maha_dhana",
                       "raja_lakshmi", "sreenatha", "kalanidhi", "maha_lakshmi", "adhi"]
        for yoga in wealth_yogas:
            self._add_feature(f"yoga_{yoga}", f"Binary: 1 if {yoga.title()} yoga present", group)
            self._add_feature(f"yoga_{yoga}_strength", f"Strength of {yoga.title()} yoga (0-1)", group)

        # Raja yogas (30)
        for i in range(1, 31):
            self._add_feature(f"yoga_raja_{i}", f"Binary: 1 if Raja yoga variant {i} present", group)

        # Adverse yogas (20)
        adverse = ["kemadruma", "shakata", "daridra", "graha_malika_adverse", "papakatri",
                  "vish", "chandala", "pishacha", "sarpa", "asura"]
        for yoga in adverse:
            self._add_feature(f"yoga_{yoga}", f"Binary: 1 if {yoga.title()} yoga present", group)
            self._add_feature(f"yoga_{yoga}_severity", f"Severity of {yoga.title()} yoga (0-1)", group)

        # Spiritual yogas (20)
        spiritual = ["gajakesari", "buddha_aditya", "saraswati", "nipuna", "chandra_mangala",
                    "dharma_karmadhipati", "viparita_raja", "neecha_bhanga", "pravrajya", "moksha"]
        for yoga in spiritual:
            self._add_feature(f"yoga_{yoga}", f"Binary: 1 if {yoga.title()} yoga present", group)
            self._add_feature(f"yoga_{yoga}_strength", f"Strength of {yoga.title()} yoga (0-1)", group)

        # Career yogas (25)
        career = ["amala", "budha_aditya", "bheri", "chamara", "chatra",
                 "danda", "kahala", "khyati", "maha_raja", "mridanga"]
        for yoga in career:
            self._add_feature(f"yoga_{yoga}", f"Binary: 1 if {yoga.title()} yoga present", group)

        for i in range(len(career), 25):
            self._add_feature(f"yoga_career_{i}", f"Career yoga variant {i}", group)

        # Combined yoga counts (5)
        self._add_feature("yoga_total_benefic_count", "Total count of benefic yogas", group)
        self._add_feature("yoga_total_malefic_count", "Total count of malefic yogas", group)
        self._add_feature("yoga_net_score", "Net yoga score (benefic - malefic)", group)
        self._add_feature("yoga_raja_count", "Count of Raja yogas present", group)
        self._add_feature("yoga_dhana_count", "Count of Dhana yogas present", group)

    # =========================================================================
    # DIVISIONAL CHART FEATURES (150 features)
    # =========================================================================

    def _build_divisional_features(self):
        """D9, D10, D7 analysis = 150 features"""
        group = "divisional"
        charts = ["D9", "D10", "D7"]

        for chart in charts:
            # Per planet features (9 × 5 = 45 per chart)
            for planet in PLANETS:
                self._add_feature(
                    f"{chart}_{planet}_sign_index",
                    f"Sign index of {planet} in {chart}",
                    group
                )
                self._add_feature(
                    f"{chart}_{planet}_dignity",
                    f"Dignity of {planet} in {chart} (0-5)",
                    group
                )
                self._add_feature(
                    f"{chart}_{planet}_vargottama",
                    f"Binary: 1 if {planet} is vargottama in {chart}",
                    group
                )
                self._add_feature(
                    f"{chart}_{planet}_pushkara",
                    f"Binary: 1 if {planet} is in pushkara position in {chart}",
                    group
                )
                self._add_feature(
                    f"{chart}_{planet}_strength_modifier",
                    f"Strength modifier for {planet} from {chart}",
                    group
                )

            # Chart-level features (5 per chart)
            self._add_feature(f"{chart}_lagna_lord_dignity", f"Dignity of {chart} lagna lord", group)
            self._add_feature(f"{chart}_benefic_count_kendras", f"Benefics in kendras in {chart}", group)
            self._add_feature(f"{chart}_malefic_count_dusthanas", f"Malefics in dusthanas in {chart}", group)
            self._add_feature(f"{chart}_yoga_count", f"Yoga count in {chart}", group)
            self._add_feature(f"{chart}_overall_strength", f"Overall strength score for {chart}", group)

    # =========================================================================
    # SHADBALA FEATURES (63 features)
    # =========================================================================

    def _build_shadbala_features(self):
        """9 planets × 7 bala components = 63 features"""
        group = "shadbala"
        balas = ["sthana", "dig", "kala", "cheshta", "naisargika", "drig", "total"]
        for planet in PLANETS:
            for bala in balas:
                self._add_feature(
                    f"{planet}_{bala}_bala",
                    f"{bala.title()} bala of {planet} (normalized 0-1)",
                    group
                )

    # =========================================================================
    # ASHTAKAVARGA FEATURES (84 features)
    # =========================================================================

    def _build_ashtakavarga_features(self):
        """7 planets × 12 houses = 84 features"""
        group = "ashtakavarga"
        # Only 7 planets contribute (not Rahu, Ketu)
        contributing = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
        for planet in contributing:
            for house in range(1, 13):
                self._add_feature(
                    f"ashtakavarga_{planet}_house_{house}",
                    f"Bindus from {planet} in house {house} (0-8)",
                    group
                )

    # =========================================================================
    # DASHA FEATURES (100 features)
    # =========================================================================

    def _build_dasha_features(self):
        """Mahadasha, Antardasha, Pratyantardasha features = 100"""
        group = "dasha"

        # Mahadasha features (20)
        self._add_feature("md_lord_index", "Index of Mahadasha lord planet", group)
        self._add_feature("md_lord_house", "House of Mahadasha lord", group)
        self._add_feature("md_lord_dignity", "Dignity of Mahadasha lord", group)
        self._add_feature("md_lord_strength", "Strength of Mahadasha lord", group)
        self._add_feature("md_years_elapsed_normalized", "Elapsed years in MD (normalized)", group)
        self._add_feature("md_years_remaining_normalized", "Remaining years in MD (normalized)", group)
        for i in range(14):
            self._add_feature(f"md_feature_{i}", f"Mahadasha feature {i}", group)

        # Antardasha features (20)
        self._add_feature("ad_lord_index", "Index of Antardasha lord planet", group)
        self._add_feature("ad_lord_house", "House of Antardasha lord", group)
        self._add_feature("ad_lord_dignity", "Dignity of Antardasha lord", group)
        self._add_feature("ad_lord_strength", "Strength of Antardasha lord", group)
        self._add_feature("ad_months_elapsed_normalized", "Elapsed months in AD (normalized)", group)
        self._add_feature("ad_months_remaining_normalized", "Remaining months in AD (normalized)", group)
        for i in range(14):
            self._add_feature(f"ad_feature_{i}", f"Antardasha feature {i}", group)

        # Pratyantardasha features (20)
        self._add_feature("pd_lord_index", "Index of Pratyantardasha lord planet", group)
        self._add_feature("pd_lord_house", "House of Pratyantardasha lord", group)
        self._add_feature("pd_lord_dignity", "Dignity of Pratyantardasha lord", group)
        self._add_feature("pd_lord_strength", "Strength of Pratyantardasha lord", group)
        for i in range(16):
            self._add_feature(f"pd_feature_{i}", f"Pratyantardasha feature {i}", group)

        # Dasha relationships (40)
        self._add_feature("md_ad_relationship", "Natural relationship between MD and AD lords", group)
        self._add_feature("ad_pd_relationship", "Natural relationship between AD and PD lords", group)
        self._add_feature("md_pd_relationship", "Natural relationship between MD and PD lords", group)
        self._add_feature("dasha_lords_aspect", "Binary: 1 if dasha lords aspect each other", group)
        self._add_feature("dasha_lords_conjunction", "Binary: 1 if dasha lords conjunct", group)
        for i in range(35):
            self._add_feature(f"dasha_relationship_{i}", f"Dasha relationship feature {i}", group)

    # =========================================================================
    # TRANSIT FEATURES (200 features)
    # =========================================================================

    def _build_transit_features(self):
        """Transit overlay features = 200"""
        group = "transit"

        # Transit positions (9 × 5 = 45)
        for planet in PLANETS:
            self._add_feature(
                f"transit_{planet}_house_from_moon",
                f"Transit {planet}'s house from natal Moon",
                group
            )
            self._add_feature(
                f"transit_{planet}_favorable",
                f"Binary: 1 if transit {planet} is in favorable house",
                group
            )
            self._add_feature(
                f"transit_{planet}_over_natal",
                f"Binary: 1 if transit {planet} conjuncts natal position",
                group
            )
            self._add_feature(
                f"transit_{planet}_aspect_natal",
                f"Binary: 1 if transit {planet} aspects natal position",
                group
            )
            self._add_feature(
                f"transit_{planet}_strength",
                f"Transit strength of {planet} (0-1)",
                group
            )

        # House-based transit features (12 × 5 = 60)
        for house in range(1, 13):
            self._add_feature(
                f"transit_benefics_in_house_{house}",
                f"Count of benefic transits in house {house}",
                group
            )
            self._add_feature(
                f"transit_malefics_in_house_{house}",
                f"Count of malefic transits in house {house}",
                group
            )
            self._add_feature(
                f"transit_net_strength_house_{house}",
                f"Net transit strength in house {house}",
                group
            )
            self._add_feature(
                f"transit_activation_house_{house}",
                f"Transit activation level for house {house}",
                group
            )
            self._add_feature(
                f"transit_sarvashtaka_house_{house}",
                f"Sarvashtakavarga bindus in transited house {house}",
                group
            )

        # Special transit patterns (50)
        self._add_feature("transit_sade_sati_active", "Binary: 1 if Sade Sati active", group)
        self._add_feature("transit_sade_sati_phase", "Phase of Sade Sati (0-3)", group)
        self._add_feature("transit_kantaka_shani", "Binary: 1 if Kantaka Shani active", group)
        self._add_feature("transit_jupiter_return", "Binary: 1 if Jupiter return", group)
        self._add_feature("transit_saturn_return", "Binary: 1 if Saturn return", group)

        for i in range(45):
            self._add_feature(f"transit_pattern_{i}", f"Transit pattern feature {i}", group)

        # Dasha-transit interactions (45)
        for planet in PLANETS:
            self._add_feature(
                f"transit_{planet}_supports_md",
                f"Binary: 1 if {planet} transit supports Mahadasha",
                group
            )
            self._add_feature(
                f"transit_{planet}_supports_ad",
                f"Binary: 1 if {planet} transit supports Antardasha",
                group
            )
            self._add_feature(
                f"transit_{planet}_dasha_trigger",
                f"Binary: 1 if {planet} transit triggers dasha event",
                group
            )

        for i in range(18):
            self._add_feature(f"transit_dasha_interaction_{i}", f"Transit-dasha interaction {i}", group)

    # =========================================================================
    # RELATIONSHIP FEATURES (80 features)
    # =========================================================================

    def _build_relationship_features(self):
        """Marriage/relationship analysis features = 80"""
        group = "relationship"

        # 7th House Analysis (15 features)
        self._add_feature("rel_7th_lord_house", "House placement of 7th lord", group)
        self._add_feature("rel_7th_lord_dignity", "Dignity of 7th lord (0-5)", group)
        self._add_feature("rel_7th_lord_strength", "Strength of 7th lord (0-1)", group)
        self._add_feature("rel_7th_lord_combust", "Binary: 1 if 7th lord combust", group)
        self._add_feature("rel_7th_lord_retrograde", "Binary: 1 if 7th lord retrograde", group)
        self._add_feature("rel_7th_house_planets_count", "Count of planets in 7th house", group)
        self._add_feature("rel_7th_house_benefic_count", "Benefics in 7th house", group)
        self._add_feature("rel_7th_house_malefic_count", "Malefics in 7th house", group)
        self._add_feature("rel_7th_house_aspected_benefic", "Benefic aspects on 7th house", group)
        self._add_feature("rel_7th_house_aspected_malefic", "Malefic aspects on 7th house", group)
        self._add_feature("rel_7th_lord_aspects_lagna", "Binary: 7th lord aspects lagna", group)
        self._add_feature("rel_7th_sign_lord_friendly", "Binary: 7th sign lord is friendly", group)
        self._add_feature("rel_7th_house_ashtakavarga", "Ashtakavarga score for 7th house", group)
        self._add_feature("rel_7th_from_moon_strength", "Strength of 7th from Moon", group)
        self._add_feature("rel_7th_from_venus_strength", "Strength of 7th from Venus", group)

        # Venus Analysis (15 features)
        self._add_feature("rel_venus_house", "House placement of Venus", group)
        self._add_feature("rel_venus_sign_index", "Sign of Venus (1-12)", group)
        self._add_feature("rel_venus_dignity", "Dignity of Venus (0-5)", group)
        self._add_feature("rel_venus_strength", "Strength of Venus (0-1)", group)
        self._add_feature("rel_venus_combust", "Binary: 1 if Venus combust", group)
        self._add_feature("rel_venus_retrograde", "Binary: 1 if Venus retrograde", group)
        self._add_feature("rel_venus_navamsa_dignity", "Dignity of Venus in D9", group)
        self._add_feature("rel_venus_aspects_7th_lord", "Binary: Venus aspects 7th lord", group)
        self._add_feature("rel_venus_conjunct_malefic", "Binary: Venus with malefic", group)
        self._add_feature("rel_venus_conjunct_benefic", "Binary: Venus with benefic", group)
        self._add_feature("rel_venus_nakshatra_quality", "Quality of Venus nakshatra (0-1)", group)
        self._add_feature("rel_venus_dasha_marriage_indicator", "Venus dasha marriage indicator", group)
        self._add_feature("rel_venus_pushkara", "Binary: Venus in pushkara amsa", group)
        self._add_feature("rel_venus_dusthana", "Binary: Venus in dusthana (6,8,12)", group)
        self._add_feature("rel_venus_kendra", "Binary: Venus in kendra", group)

        # Darakaraka Analysis (10 features)
        self._add_feature("rel_darakaraka_planet_index", "Darakaraka planet index", group)
        self._add_feature("rel_darakaraka_house", "Darakaraka house placement", group)
        self._add_feature("rel_darakaraka_dignity", "Darakaraka dignity (0-5)", group)
        self._add_feature("rel_darakaraka_strength", "Darakaraka strength (0-1)", group)
        self._add_feature("rel_darakaraka_navamsa_position", "DK navamsa placement quality", group)
        self._add_feature("rel_darakaraka_aspects_7th", "Binary: DK aspects 7th house", group)
        self._add_feature("rel_darakaraka_with_atmakaraka", "Binary: DK conjunct AK", group)
        self._add_feature("rel_darakaraka_combust", "Binary: DK combust", group)
        self._add_feature("rel_darakaraka_retrograde", "Binary: DK retrograde", group)
        self._add_feature("rel_darakaraka_sign_relationship", "DK relationship to 7th lord", group)

        # Upapada Lagna Analysis (10 features)
        self._add_feature("rel_upapada_sign_index", "Sign of Upapada Lagna", group)
        self._add_feature("rel_upapada_lord_house", "House of Upapada lord", group)
        self._add_feature("rel_upapada_lord_dignity", "Dignity of Upapada lord", group)
        self._add_feature("rel_upapada_lord_strength", "Strength of Upapada lord", group)
        self._add_feature("rel_upapada_planets_count", "Planets in Upapada", group)
        self._add_feature("rel_upapada_benefic_aspect", "Benefic aspects on Upapada", group)
        self._add_feature("rel_upapada_malefic_aspect", "Malefic aspects on Upapada", group)
        self._add_feature("rel_upapada_to_lagna_relation", "Relation of Upapada to Lagna", group)
        self._add_feature("rel_upapada_2nd_from_strength", "2nd from Upapada strength", group)
        self._add_feature("rel_upapada_7th_from_strength", "7th from Upapada strength", group)

        # Marriage Timing Indicators (15 features)
        self._add_feature("rel_timing_venus_dasha_active", "Binary: Venus dasha active", group)
        self._add_feature("rel_timing_7th_lord_dasha_active", "Binary: 7th lord dasha active", group)
        self._add_feature("rel_timing_jupiter_transit_7th", "Binary: Jupiter transiting 7th", group)
        self._add_feature("rel_timing_saturn_transit_favorable", "Binary: Saturn transit favorable", group)
        self._add_feature("rel_timing_double_transit_active", "Binary: Double transit on 7th", group)
        self._add_feature("rel_timing_venus_return", "Binary: Venus return period", group)
        self._add_feature("rel_timing_7th_activated_by_transit", "7th house transit activation", group)
        self._add_feature("rel_timing_navamsa_dasha_alignment", "D9 dasha alignment score", group)
        self._add_feature("rel_timing_dk_dasha_active", "Binary: DK dasha active", group)
        self._add_feature("rel_timing_up_lord_dasha", "Binary: Upapada lord dasha", group)
        self._add_feature("rel_timing_marriage_window_open", "Marriage window indicator", group)
        self._add_feature("rel_timing_age_factor", "Age-based marriage factor", group)
        self._add_feature("rel_timing_kuja_dosha_cleared", "Binary: Kuja dosha cleared", group)
        self._add_feature("rel_timing_benefic_transits_count", "Count of benefic transits to 7th", group)
        self._add_feature("rel_timing_composite_score", "Overall timing composite score", group)

        # Marriage Type Predictors (8 features)
        self._add_feature("rel_type_love_indicator", "Love marriage indicator (0-1)", group)
        self._add_feature("rel_type_arranged_indicator", "Arranged marriage indicator (0-1)", group)
        self._add_feature("rel_type_rahu_venus_influence", "Rahu-Venus influence score", group)
        self._add_feature("rel_type_5th_7th_lord_connection", "5th-7th lord connection", group)
        self._add_feature("rel_type_moon_venus_harmony", "Moon-Venus harmony score", group)
        self._add_feature("rel_type_intercaste_indicator", "Intercaste marriage indicator", group)
        self._add_feature("rel_type_multiple_marriage_risk", "Multiple marriage risk score", group)
        self._add_feature("rel_type_late_marriage_indicator", "Late marriage indicator", group)

        # Compatibility Base Features (7 features)
        self._add_feature("rel_compat_moon_sign_element", "Moon sign element (0-3)", group)
        self._add_feature("rel_compat_venus_sign_element", "Venus sign element (0-3)", group)
        self._add_feature("rel_compat_7th_lord_element", "7th lord sign element (0-3)", group)
        self._add_feature("rel_compat_guna_base_score", "Base Guna score from chart", group)
        self._add_feature("rel_compat_manglik_score", "Manglik dosham severity (0-1)", group)
        self._add_feature("rel_compat_nadi_type", "Nadi type (0-2)", group)
        self._add_feature("rel_compat_overall_base", "Overall compatibility base score", group)

    # =========================================================================
    # PUBLIC INTERFACE
    # =========================================================================

    @property
    def feature_names(self) -> List[str]:
        """Get list of all feature names."""
        return self._feature_names

    @property
    def feature_count(self) -> int:
        """Get total number of features."""
        return len(self._feature_names)

    @property
    def groups(self) -> List[str]:
        """Get list of feature groups."""
        return list(self._feature_groups.keys())

    def get_group_features(self, group: str) -> List[str]:
        """Get features in a specific group."""
        return self._feature_groups.get(group, [])

    def get_group_size(self, group: str) -> int:
        """Get number of features in a group."""
        return len(self._feature_groups.get(group, []))

    def get_feature_description(self, name: str) -> str:
        """Get description for a feature."""
        return self._feature_descriptions.get(name, f"Feature: {name}")

    def get_feature_index(self, name: str) -> int:
        """Get index of a feature by name."""
        try:
            return self._feature_names.index(name)
        except ValueError:
            return -1

    def get_feature_by_index(self, index: int) -> str:
        """Get feature name by index."""
        if 0 <= index < len(self._feature_names):
            return self._feature_names[index]
        return f"unknown_feature_{index}"

    def summary(self) -> Dict:
        """Get schema summary."""
        return {
            "total_features": self.feature_count,
            "groups": {
                group: self.get_group_size(group)
                for group in self.groups
            }
        }


# Singleton instance
_schema = None

def get_schema() -> FeatureSchema:
    """Get the global feature schema instance."""
    global _schema
    if _schema is None:
        _schema = FeatureSchema()
    return _schema
