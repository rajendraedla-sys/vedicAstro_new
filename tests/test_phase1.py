"""
Phase 1 Architecture Tests - Core Computation Expansion

Tests for:
- Navamsa (D-9) computation and Vargottama detection
- Special Lagnas (AL, UL, HL, GL)
- Jaimini Chara Karakas
- Gochara (Transits from Moon)
- Tajaka (Varshaphala) Annual Charts
"""

import pytest
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from divisional_charts import (
    compute_navamsa,
    check_mrityu_bhaga,
    compute_d10_dashamsa,
    compute_d7_saptamsa,
    get_d9_strength_modifier,
    compute_all_d9_positions,
    get_vargottama_planets,
    get_pushkara_planets,
    get_d9_dignity,
    PUSHKARA_NAVAMSAS
)

from special_lagnas import (
    compute_arudha_lagna,
    compute_upapada_lagna,
    compute_hora_lagna,
    compute_ghati_lagna,
    compute_all_special_lagnas,
    get_special_lagna_summary
)

from jaimini_karakas import (
    compute_chara_karakas,
    get_atmakaraka_placement,
    get_karaka_for_topic,
    get_karaka_summary,
    KARAKA_DEFINITIONS,
    ATMAKARAKA_LESSONS
)

from gochara import (
    compute_house_from_moon,
    compute_gochara_from_moon,
    compute_sade_sati,
    compute_small_panoti,
    compute_jupiter_transit,
    compute_rahu_ketu_transit,
    compute_gochara_forecast,
    get_sign_number,
    get_sign_name,
    GOCHARA_FAVORABLE
)

from tajaka import (
    compute_muntha,
    compute_year_lord,
    compute_saham,
    compute_all_sahams,
    check_ithasala_yoga,
    compute_tajaka_yogas,
    compute_varshaphala,
    normalize_degree,
    degree_to_sign,
    TAJAKA_YOGAS,
    SAHAMS
)


# ============================================================================
# NAVAMSA (D-9) TESTS
# ============================================================================

class TestNavamsa:
    """Tests for Navamsa computation and related functions."""

    def test_vargottama_detection_aries_first_navamsa(self):
        """Planet at 2° Aries should be in Aries navamsa (Vargottama)."""
        # First navamsa of Aries (0-3°20') is Aries
        result = compute_navamsa(2.0)  # 2° Aries
        assert result["d9_sign"] == "Aries"
        assert result["d1_sign"] == "Aries"
        assert result["is_vargottama"] == True

    def test_navamsa_second_division(self):
        """Planet at 5° Aries should be in Taurus navamsa."""
        # 3.33-6.67° = Taurus (navamsa 2)
        result = compute_navamsa(5.0)  # 5° Aries
        assert result["d9_sign"] == "Taurus"
        assert result["navamsa_num"] == 2
        assert result["is_vargottama"] == False

    def test_navamsa_fixed_sign_taurus(self):
        """Test navamsa for fixed sign (Taurus) - starts from Leo."""
        # Taurus is fixed sign, navamsa starts from Leo
        result = compute_navamsa(32.0)  # 2° Taurus (30 + 2)
        assert result["d1_sign"] == "Taurus"
        # First navamsa of fixed sign = Leo
        assert result["d9_sign"] == "Leo"

    def test_navamsa_dual_sign_gemini(self):
        """Test navamsa for dual sign (Gemini) - starts from Sagittarius."""
        # Gemini is dual sign, navamsa starts from Sagittarius
        result = compute_navamsa(62.0)  # 2° Gemini (60 + 2)
        assert result["d1_sign"] == "Gemini"
        assert result["d9_sign"] == "Sagittarius"  # First navamsa of dual sign

    def test_navamsa_index_boundaries(self):
        """Test navamsa at exact boundaries."""
        # Each navamsa spans 3°20' = 3.333...°
        # At exactly 3.34°, should be in 2nd navamsa
        result = compute_navamsa(3.34)  # Just past first navamsa of Aries
        assert result["navamsa_num"] == 2  # Second navamsa
        assert result["d9_sign"] == "Taurus"

    def test_pushkara_navamsa_flag(self):
        """Test Pushkara Navamsa detection in result."""
        # Check that is_pushkara is returned
        result = compute_navamsa(15.0)  # Mid-Aries
        assert "is_pushkara" in result
        assert isinstance(result["is_pushkara"], bool)

    def test_mrityu_bhaga_check(self):
        """Test Mrityu Bhaga (death degree) detection."""
        # Sun's Mrityu Bhaga in Aries is 20°
        result = check_mrityu_bhaga("Sun", "Aries", 20.0)
        assert result == True

        # Sun at 10° Aries - not Mrityu Bhaga
        result_far = check_mrityu_bhaga("Sun", "Aries", 10.0)
        assert result_far == False

    def test_dashamsa_computation(self):
        """Test D-10 (Dashamsa) computation."""
        result = compute_d10_dashamsa(45.0)  # 15° Taurus
        assert "d10_sign" in result
        assert "d10_lord" in result
        assert "dashamsa_num" in result

    def test_saptamsa_computation(self):
        """Test D-7 (Saptamsa) computation."""
        result = compute_d7_saptamsa(15.0)  # 15° Aries
        assert "d7_sign" in result
        assert "d7_lord" in result
        assert "saptamsa_num" in result

    def test_d9_strength_modifier_vargottama(self):
        """Test D-9 strength modifier for Vargottama planet."""
        d9_data = {"is_vargottama": True, "is_pushkara": False, "is_mrityu_bhaga": False}
        modifier = get_d9_strength_modifier("Sun", d9_data)
        assert modifier == 1.2

    def test_d9_strength_modifier_mrityu_bhaga(self):
        """Test D-9 strength modifier for Mrityu Bhaga."""
        d9_data = {"is_vargottama": False, "is_pushkara": False, "is_mrityu_bhaga": True}
        modifier = get_d9_strength_modifier("Sun", d9_data)
        assert modifier == 0.7

    def test_d9_strength_modifier_pushkara(self):
        """Test D-9 strength modifier for Pushkara Navamsa."""
        d9_data = {"is_vargottama": False, "is_pushkara": True, "is_mrityu_bhaga": False}
        modifier = get_d9_strength_modifier("Sun", d9_data)
        assert modifier == 1.1

    def test_navamsa_full_cycle(self):
        """Test navamsa computation across all 12 signs."""
        for sign_num in range(12):
            longitude = sign_num * 30 + 15  # Middle of each sign
            result = compute_navamsa(longitude)
            assert "d9_sign" in result
            assert "d1_sign" in result
            assert 1 <= result["navamsa_num"] <= 9

    def test_d9_dignity(self):
        """Test D-9 dignity computation."""
        # Sun exalted in Aries
        assert get_d9_dignity("Sun", "Aries") == "exalted"
        # Sun debilitated in Libra
        assert get_d9_dignity("Sun", "Libra") == "debilitated"
        # Sun in own sign Leo
        assert get_d9_dignity("Sun", "Leo") == "own"

    def test_compute_all_d9_positions(self):
        """Test computing D-9 for all planets."""
        planets = {
            "Sun": {"longitude": 15.0, "degree": 15.0, "sign": "Aries"},
            "Moon": {"longitude": 105.0, "degree": 15.0, "sign": "Cancer"},
        }
        result = compute_all_d9_positions(planets)
        assert "Sun" in result
        assert "Moon" in result
        assert "d9_sign" in result["Sun"]


# ============================================================================
# SPECIAL LAGNAS TESTS
# ============================================================================

class TestSpecialLagnas:
    """Tests for Special Lagna computations."""

    @pytest.fixture
    def sample_planets(self):
        """Sample planetary positions for testing."""
        return {
            "Sun": {"sign": "Aries", "sign_num": 1},
            "Moon": {"sign": "Cancer", "sign_num": 4},
            "Mars": {"sign": "Capricorn", "sign_num": 10},
            "Mercury": {"sign": "Pisces", "sign_num": 12},
            "Jupiter": {"sign": "Sagittarius", "sign_num": 9},
            "Venus": {"sign": "Taurus", "sign_num": 2},
            "Saturn": {"sign": "Aquarius", "sign_num": 11}
        }

    @pytest.fixture
    def sample_house_lords(self):
        """Sample house lords for testing (Scorpio Lagna)."""
        return {
            1: "Mars",    # Scorpio
            2: "Jupiter", # Sagittarius
            3: "Saturn",  # Capricorn
            4: "Saturn",  # Aquarius
            5: "Jupiter", # Pisces
            6: "Mars",    # Aries
            7: "Venus",   # Taurus
            8: "Mercury", # Gemini
            9: "Moon",    # Cancer
            10: "Sun",    # Leo
            11: "Mercury",# Virgo
            12: "Venus"   # Libra
        }

    def test_arudha_lagna_basic(self, sample_house_lords, sample_planets):
        """Test basic Arudha Lagna computation."""
        result = compute_arudha_lagna(
            lagna_sign_num=8,  # Scorpio
            house_lords=sample_house_lords,
            planets=sample_planets
        )
        assert "sign" in result
        assert "house" in result
        assert 1 <= result["sign_num"] <= 12

    def test_arudha_lagna_has_interpretation(self, sample_house_lords, sample_planets):
        """Test that AL includes interpretation."""
        result = compute_arudha_lagna(
            lagna_sign_num=8,
            house_lords=sample_house_lords,
            planets=sample_planets
        )
        assert "interpretation" in result
        assert len(result["interpretation"]) > 0

    def test_upapada_lagna(self, sample_house_lords, sample_planets):
        """Test Upapada Lagna (spouse indicator) computation."""
        result = compute_upapada_lagna(
            lagna_sign_num=8,
            house_lords=sample_house_lords,
            planets=sample_planets
        )
        assert "sign" in result
        assert "sign_num" in result
        assert 1 <= result["sign_num"] <= 12

    def test_upapada_spouse_qualities(self, sample_house_lords, sample_planets):
        """Test that UL includes spouse qualities."""
        result = compute_upapada_lagna(
            lagna_sign_num=8,
            house_lords=sample_house_lords,
            planets=sample_planets
        )
        assert "spouse_qualities" in result
        assert "nature" in result["spouse_qualities"]

    def test_hora_lagna(self):
        """Test Hora Lagna (wealth indicator) computation."""
        result = compute_hora_lagna(
            jd=2459000.5,  # Some Julian Date
            birth_hour_ut=14.5,  # 2:30 PM UT
            lagna_longitude=30.0  # Taurus Lagna
        )
        assert "sign" in result
        assert 1 <= result["sign_num"] <= 12
        assert "interpretation" in result

    def test_ghati_lagna(self):
        """Test Ghati Lagna (power indicator) computation."""
        result = compute_ghati_lagna(
            jd=2459000.5,
            birth_hour_ut=10.0,
            lagna_longitude=0.0  # Aries Lagna
        )
        assert "sign" in result
        assert 1 <= result["sign_num"] <= 12
        assert "ghatis_from_sunrise" in result

    def test_all_special_lagnas(self, sample_house_lords, sample_planets):
        """Test computation of all special lagnas together."""
        result = compute_all_special_lagnas(
            jd=2459000.5,
            birth_hour_ut=14.5,
            lagna_sign_num=8,
            lagna_longitude=225.0,  # Scorpio
            house_lords=sample_house_lords,
            planets=sample_planets
        )
        assert "arudha_lagna" in result
        assert "upapada_lagna" in result
        assert "hora_lagna" in result
        assert "ghati_lagna" in result

    def test_special_lagna_summary(self, sample_house_lords, sample_planets):
        """Test special lagna summary generation."""
        all_lagnas = compute_all_special_lagnas(
            jd=2459000.5,
            birth_hour_ut=14.5,
            lagna_sign_num=8,
            lagna_longitude=225.0,
            house_lords=sample_house_lords,
            planets=sample_planets
        )
        summary = get_special_lagna_summary(all_lagnas)
        assert isinstance(summary, str)
        assert "Arudha" in summary or "Upapada" in summary


# ============================================================================
# JAIMINI KARAKAS TESTS
# ============================================================================

class TestJaiminiKarakas:
    """Tests for Jaimini Chara Karaka computation."""

    @pytest.fixture
    def sample_planets_with_degrees(self):
        """Sample planets with degrees for karaka computation."""
        return {
            "Sun": {"degree": 25.5, "sign": "Aries", "house": 1},
            "Moon": {"degree": 12.3, "sign": "Cancer", "house": 4},
            "Mars": {"degree": 28.7, "sign": "Scorpio", "house": 8},  # Highest - AK
            "Mercury": {"degree": 8.2, "sign": "Gemini", "house": 3},
            "Jupiter": {"degree": 18.9, "sign": "Sagittarius", "house": 9},
            "Venus": {"degree": 22.1, "sign": "Libra", "house": 7},
            "Saturn": {"degree": 5.5, "sign": "Capricorn", "house": 10}
        }

    def test_karakas_sorted_by_degree(self, sample_planets_with_degrees):
        """Test that karakas are assigned in descending degree order."""
        karakas = compute_chara_karakas(sample_planets_with_degrees)

        # Mars has highest degree (28.7) - should be Atmakaraka
        assert karakas["atmakaraka"]["planet"] == "Mars"

        # Verify descending order
        karaka_order = [
            "atmakaraka", "amatyakaraka", "bhratrikaraka", "matrikaraka",
            "pitrikaraka", "putrakaraka", "gnatikaraka"
        ]
        degrees = [karakas[k]["degree"] for k in karaka_order if k in karakas]
        assert degrees == sorted(degrees, reverse=True)

    def test_all_eight_karakas_assigned(self, sample_planets_with_degrees):
        """Test that all 8 karakas are assigned when 8 planets available."""
        # Add Rahu for 8th karaka
        planets = sample_planets_with_degrees.copy()
        planets["Rahu"] = {"degree": 15.0, "sign": "Leo", "house": 5}

        karakas = compute_chara_karakas(planets)

        expected_karakas = [
            "atmakaraka", "amatyakaraka", "bhratrikaraka", "matrikaraka",
            "pitrikaraka", "putrakaraka", "gnatikaraka", "darakaraka"
        ]

        for karaka in expected_karakas:
            assert karaka in karakas, f"Missing karaka: {karaka}"

    def test_atmakaraka_life_lesson(self, sample_planets_with_degrees):
        """Test that Atmakaraka includes life lesson interpretation."""
        karakas = compute_chara_karakas(sample_planets_with_degrees)

        ak = karakas["atmakaraka"]
        assert "life_lesson" in ak
        assert "lesson" in ak["life_lesson"]
        assert "theme" in ak["life_lesson"]

    def test_darakaraka_spouse_qualities(self, sample_planets_with_degrees):
        """Test that Darakaraka includes spouse quality interpretation."""
        planets = sample_planets_with_degrees.copy()
        planets["Rahu"] = {"degree": 3.0, "sign": "Leo", "house": 5}  # Lowest

        karakas = compute_chara_karakas(planets)

        if "darakaraka" in karakas:
            dk = karakas["darakaraka"]
            assert "spouse_qualities" in dk

    def test_amatyakaraka_career_indication(self, sample_planets_with_degrees):
        """Test that Amatyakaraka includes career indication."""
        karakas = compute_chara_karakas(sample_planets_with_degrees)

        amk = karakas["amatyakaraka"]
        assert "career_indications" in amk

    def test_karaka_definitions_complete(self):
        """Test that all karaka definitions are present."""
        expected = [
            "atmakaraka", "amatyakaraka", "bhratrikaraka", "matrikaraka",
            "pitrikaraka", "putrakaraka", "gnatikaraka", "darakaraka"
        ]
        for karaka in expected:
            assert karaka in KARAKA_DEFINITIONS
            assert "abbreviation" in KARAKA_DEFINITIONS[karaka]
            assert "meaning" in KARAKA_DEFINITIONS[karaka]

    def test_get_karaka_for_topic(self, sample_planets_with_degrees):
        """Test topic-based karaka retrieval."""
        karakas = compute_chara_karakas(sample_planets_with_degrees)

        career_karaka = get_karaka_for_topic(karakas, "career")
        assert career_karaka == karakas.get("amatyakaraka")

        soul_karaka = get_karaka_for_topic(karakas, "soul")
        assert soul_karaka == karakas.get("atmakaraka")

    def test_karaka_summary(self, sample_planets_with_degrees):
        """Test karaka summary generation."""
        karakas = compute_chara_karakas(sample_planets_with_degrees)
        summary = get_karaka_summary(karakas)

        assert isinstance(summary, str)
        assert "Atmakaraka" in summary
        assert "Mars" in summary  # Since Mars is AK


# ============================================================================
# GOCHARA (TRANSITS) TESTS
# ============================================================================

class TestGochara:
    """Tests for Gochara (transit) computations."""

    def test_house_from_moon_calculation(self):
        """Test house calculation from Moon sign."""
        # Moon in Aries (1), planet in Aries (1) = 1st house
        assert compute_house_from_moon(1, 1) == 1

        # Moon in Aries (1), planet in Taurus (2) = 2nd house
        assert compute_house_from_moon(2, 1) == 2

        # Moon in Aries (1), planet in Pisces (12) = 12th house
        assert compute_house_from_moon(12, 1) == 12

        # Moon in Scorpio (8), planet in Aries (1) = 6th house
        assert compute_house_from_moon(1, 8) == 6

    def test_sign_number_conversion(self):
        """Test sign name to number conversion."""
        assert get_sign_number("Aries") == 1
        assert get_sign_number("Taurus") == 2
        assert get_sign_number("Pisces") == 12
        assert get_sign_number("Invalid") == 0

    def test_sign_name_conversion(self):
        """Test sign number to name conversion."""
        assert get_sign_name(1) == "Aries"
        assert get_sign_name(12) == "Pisces"
        assert get_sign_name(0) == ""
        assert get_sign_name(13) == ""

    def test_gochara_from_moon(self):
        """Test Gochara computation from Moon sign."""
        transit_planets = {
            "Sun": {"sign": "Leo", "degree": 15.0},
            "Moon": {"sign": "Scorpio", "degree": 10.0},
            "Mars": {"sign": "Aries", "degree": 20.0},
            "Jupiter": {"sign": "Taurus", "degree": 5.0},
            "Saturn": {"sign": "Pisces", "degree": 25.0}
        }

        result = compute_gochara_from_moon(transit_planets, "Cancer")

        assert "Sun" in result
        assert "Jupiter" in result
        assert "Saturn" in result

        # Verify structure
        for planet, data in result.items():
            assert "house_from_moon" in data
            assert "is_favorable" in data
            assert "effect" in data
            assert 1 <= data["house_from_moon"] <= 12

    def test_sade_sati_detection_peak(self):
        """Test Sade-Sati detection when Saturn is over Moon."""
        # Saturn in same sign as Moon = peak phase
        result = compute_sade_sati("Cancer", "Cancer")

        assert result["is_active"] == True
        assert result["phase"] == "peak"
        assert result["saturn_house_from_moon"] == 1

    def test_sade_sati_detection_rising(self):
        """Test Sade-Sati detection when Saturn is 12th from Moon."""
        # Saturn in 12th from Moon = rising phase
        result = compute_sade_sati("Gemini", "Cancer")  # Gemini is 12th from Cancer

        assert result["is_active"] == True
        assert result["phase"] == "rising"
        assert result["saturn_house_from_moon"] == 12

    def test_sade_sati_detection_setting(self):
        """Test Sade-Sati detection when Saturn is 2nd from Moon."""
        # Saturn in 2nd from Moon = setting phase
        result = compute_sade_sati("Leo", "Cancer")  # Leo is 2nd from Cancer

        assert result["is_active"] == True
        assert result["phase"] == "setting"
        assert result["saturn_house_from_moon"] == 2

    def test_sade_sati_not_active(self):
        """Test Sade-Sati is not active when Saturn is elsewhere."""
        result = compute_sade_sati("Aries", "Cancer")  # Aries is 10th from Cancer

        assert result["is_active"] == False
        assert result["phase"] is None

    def test_sade_sati_has_remedies(self):
        """Test that Sade-Sati includes remedies."""
        result = compute_sade_sati("Cancer", "Cancer")
        assert "remedies" in result
        assert len(result["remedies"]) > 0

    def test_small_panoti_4th_house(self):
        """Test Small Panoti detection (Saturn in 4th from Moon)."""
        result = compute_small_panoti("Libra", "Cancer")  # Libra is 4th from Cancer

        assert result["is_active"] == True
        assert "Kantaka" in result["type"]

    def test_small_panoti_8th_house(self):
        """Test Small Panoti detection (Saturn in 8th from Moon)."""
        result = compute_small_panoti("Aquarius", "Cancer")  # Aquarius is 8th from Cancer

        assert result["is_active"] == True
        assert "Ashtama" in result["type"]

    def test_jupiter_transit_favorable(self):
        """Test Jupiter transit in favorable house."""
        # Jupiter in 9th from Moon is most auspicious
        result = compute_jupiter_transit("Pisces", "Cancer")  # Pisces is 9th from Cancer

        assert result["is_favorable"] == True
        assert result["house_from_moon"] == 9
        assert "special_note" in result

    def test_rahu_ketu_transit(self):
        """Test Rahu-Ketu axis transit analysis."""
        result = compute_rahu_ketu_transit("Aries", "Libra", "Cancer")

        assert "rahu" in result
        assert "ketu" in result
        assert "duration" in result

    def test_gochara_favorable_houses_defined(self):
        """Test that favorable houses are defined for all planets."""
        planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
        for planet in planets:
            assert planet in GOCHARA_FAVORABLE
            assert len(GOCHARA_FAVORABLE[planet]) > 0

    def test_gochara_forecast(self):
        """Test complete Gochara forecast generation."""
        transit_planets = {
            "Sun": {"sign": "Aries", "degree": 15.0},
            "Moon": {"sign": "Taurus", "degree": 10.0},
            "Mars": {"sign": "Gemini", "degree": 20.0},
            "Jupiter": {"sign": "Taurus", "degree": 5.0},
            "Saturn": {"sign": "Aquarius", "degree": 25.0},
            "Rahu": {"sign": "Aries", "degree": 15.0},
            "Ketu": {"sign": "Libra", "degree": 15.0}
        }

        result = compute_gochara_forecast(transit_planets, "Cancer")

        assert "current_gochara" in result
        assert "sade_sati" in result
        assert "jupiter_transit" in result
        assert "summary" in result
        assert "overall_assessment" in result["summary"]


# ============================================================================
# TAJAKA (VARSHAPHALA) TESTS
# ============================================================================

class TestTajaka:
    """Tests for Tajaka annual chart computations."""

    def test_degree_normalization(self):
        """Test degree normalization to 0-360 range."""
        assert normalize_degree(370) == 10
        assert normalize_degree(-10) == 350
        assert normalize_degree(180) == 180

    def test_degree_to_sign_conversion(self):
        """Test converting absolute degree to sign."""
        sign, deg = degree_to_sign(45)  # 15° Taurus
        assert sign == "Taurus"
        assert abs(deg - 15) < 0.01

        sign, deg = degree_to_sign(0)  # 0° Aries
        assert sign == "Aries"
        assert deg == 0

    def test_muntha_computation_first_year(self):
        """Test Muntha for first year - at natal Ascendant."""
        result = compute_muntha(1, 1)  # Aries Asc (sign 1), age 1
        assert result["muntha_sign"] == "Aries"

    def test_muntha_computation_progression(self):
        """Test Muntha progression."""
        # Second year - Muntha progresses to next sign
        result = compute_muntha(1, 2)  # Aries Asc, age 2
        assert result["muntha_sign"] == "Taurus"

    def test_muntha_full_cycle(self):
        """Test Muntha returns to natal after 12 years."""
        result = compute_muntha(1, 13)  # Aries Asc, age 13
        assert result["muntha_sign"] == "Aries"

    def test_muntha_has_interpretation(self):
        """Test Muntha includes interpretation."""
        result = compute_muntha(1, 5)
        assert "interpretation" in result
        assert len(result["interpretation"]) > 0

    def test_year_lord_sunday(self):
        """Test Year Lord for Sunday - Sun."""
        planets = {
            "Sun": {"sign": "Aries", "house": 1},
            "Moon": {"sign": "Cancer", "house": 4}
        }
        result = compute_year_lord(0, planets)  # 0 = Sunday
        assert result["year_lord"] == "Sun"

    def test_year_lord_saturday(self):
        """Test Year Lord for Saturday - Saturn."""
        planets = {"Saturn": {"sign": "Capricorn", "house": 10}}
        result = compute_year_lord(6, planets)  # 6 = Saturday
        assert result["year_lord"] == "Saturn"

    def test_saham_computation_punya(self):
        """Test Punya Saham (Fortune) computation."""
        planet_degrees = {
            "Sun": 30.0,
            "Moon": 90.0,
            "Jupiter": 240.0,
            "Saturn": 300.0,
            "Mars": 60.0,
            "Mercury": 120.0,
            "Venus": 180.0
        }

        result = compute_saham("punya", 0.0, planet_degrees, True)

        assert "degree" in result
        assert "sign" in result
        assert "signification" in result
        assert 0 <= result["degree"] < 360

    def test_all_sahams_computed(self):
        """Test computation of all Sahams."""
        planet_degrees = {
            "Sun": 30.0, "Moon": 90.0, "Jupiter": 240.0,
            "Saturn": 300.0, "Mars": 60.0, "Mercury": 120.0, "Venus": 180.0
        }

        result = compute_all_sahams(0.0, planet_degrees, True)

        # Should have all defined Sahams
        for saham_name in SAHAMS.keys():
            assert saham_name in result
            assert "sign" in result[saham_name]

    def test_ithasala_yoga_detection(self):
        """Test Ithasala (applying aspect) detection."""
        # Moon (fast) approaching Sun (slower)
        moon_data = {"longitude": 85.0, "retrograde": False}
        sun_data = {"longitude": 90.0, "retrograde": False}

        result = check_ithasala_yoga("Moon", "Sun", moon_data, sun_data)

        assert "yoga" in result
        assert "is_applying" in result
        assert "separation" in result
        assert "faster_planet" in result

    def test_tajaka_yogas_computation(self):
        """Test Tajaka Yogas computation."""
        varsha_planets = {
            "Sun": {"sign": "Leo", "house": 1, "longitude": 120.0},
            "Moon": {"sign": "Cancer", "house": 12, "longitude": 100.0},
            "Mars": {"sign": "Aries", "house": 9, "longitude": 15.0},
            "Mercury": {"sign": "Virgo", "house": 2, "longitude": 150.0},
            "Jupiter": {"sign": "Scorpio", "house": 4, "longitude": 220.0},
            "Venus": {"sign": "Libra", "house": 3, "longitude": 190.0},
            "Saturn": {"sign": "Capricorn", "house": 6, "longitude": 280.0}
        }

        yogas = compute_tajaka_yogas(varsha_planets, "Sun")

        assert isinstance(yogas, list)
        # Verify yoga structure if any found
        for yoga in yogas:
            assert "yoga" in yoga
            assert "effect" in yoga

    def test_tajaka_yogas_definitions_complete(self):
        """Test that all Tajaka yoga definitions are complete."""
        for yoga_name, yoga_data in TAJAKA_YOGAS.items():
            assert "name" in yoga_data
            assert "formation" in yoga_data
            assert "effect" in yoga_data
            assert "strength" in yoga_data

    def test_varshaphala_complete(self):
        """Test complete Varshaphala computation."""
        from datetime import datetime

        varsha_planets = {
            "Sun": {"sign": "Aries", "house": 1, "longitude": 15.0},
            "Moon": {"sign": "Cancer", "house": 4, "longitude": 100.0},
            "Mars": {"sign": "Leo", "house": 5, "longitude": 125.0},
            "Mercury": {"sign": "Pisces", "house": 12, "longitude": 350.0},
            "Jupiter": {"sign": "Taurus", "house": 2, "longitude": 45.0},
            "Venus": {"sign": "Aries", "house": 1, "longitude": 20.0},
            "Saturn": {"sign": "Aquarius", "house": 11, "longitude": 315.0}
        }

        result = compute_varshaphala(
            natal_sun_degree=15.0,
            birth_date=datetime(1990, 4, 5),
            current_year=2024,
            natal_ascendant_sign_num=1,
            varsha_planets=varsha_planets,
            varsha_ascendant_degree=10.0,
            birthday_weekday=5,  # Friday
            is_day_chart=True
        )

        assert "year" in result
        assert "muntha" in result
        assert "year_lord" in result
        assert "sahams" in result
        assert "tajaka_yogas" in result
        assert "summary" in result
        assert "overall_assessment" in result["summary"]


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestPhase1Integration:
    """Integration tests across Phase 1 modules."""

    def test_navamsa_with_karakas(self):
        """Test that D-9 positions can be used with Karakas."""
        planets = {
            "Sun": {"degree": 25.5, "sign": "Aries", "house": 1, "longitude": 25.5},
            "Moon": {"degree": 12.3, "sign": "Cancer", "house": 4, "longitude": 102.3},
            "Mars": {"degree": 28.7, "sign": "Scorpio", "house": 8, "longitude": 238.7}
        }

        # Compute karakas
        karakas = compute_chara_karakas(planets)

        # Compute D-9 for Atmakaraka
        ak_planet = karakas["atmakaraka"]["planet"]
        ak_longitude = planets[ak_planet]["longitude"]
        d9_result = compute_navamsa(ak_longitude)

        # Should be able to use together
        assert d9_result["d9_sign"] is not None
        assert karakas["atmakaraka"]["planet"] == "Mars"

    def test_gochara_with_sade_sati(self):
        """Test Gochara with Sade-Sati integration."""
        transit_planets = {
            "Saturn": {"sign": "Cancer", "degree": 15.0},
            "Jupiter": {"sign": "Taurus", "degree": 10.0}
        }

        gochara = compute_gochara_from_moon(transit_planets, "Cancer")
        sade_sati = compute_sade_sati("Cancer", "Cancer")

        # Both should indicate challenging Saturn transit
        assert gochara["Saturn"]["house_from_moon"] == 1
        assert sade_sati["is_active"] == True
        assert sade_sati["phase"] == "peak"

    def test_all_modules_importable(self):
        """Test that all Phase 1 modules are importable."""
        from divisional_charts import compute_navamsa
        from special_lagnas import compute_arudha_lagna
        from jaimini_karakas import compute_chara_karakas
        from gochara import compute_gochara_from_moon
        from tajaka import compute_varshaphala

        assert callable(compute_navamsa)
        assert callable(compute_arudha_lagna)
        assert callable(compute_chara_karakas)
        assert callable(compute_gochara_from_moon)
        assert callable(compute_varshaphala)

    def test_all_modules_have_summary_functions(self):
        """Test that all modules provide summary functions for agents."""
        from special_lagnas import get_special_lagna_summary
        from jaimini_karakas import get_karaka_summary
        from gochara import get_gochara_summary
        from tajaka import get_varshaphala_summary

        assert callable(get_special_lagna_summary)
        assert callable(get_karaka_summary)
        assert callable(get_gochara_summary)
        assert callable(get_varshaphala_summary)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
