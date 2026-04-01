import json
import hashlib
from datetime import datetime
from typing import Optional

try:
    import swisseph as swe
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    SWE_AVAILABLE = True
except ImportError:
    SWE_AVAILABLE = False

SIGN_NAMES = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

NAKSHATRA_NAMES = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishtha", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

DASHA_LORDS = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = [7, 20, 6, 10, 7, 18, 16, 19, 17]

# Nakshatra → dasha lord index mapping (nakshatra 0-based → dasha lord 0-based)
NAKSHATRA_DASHA_LORD = [
    0, 1, 2, 3, 4, 5, 6, 7, 8,  # Ashwini(Ke) ... Ashlesha(Me)
    0, 1, 2, 3, 4, 5, 6, 7, 8,  # Magha(Ke) ... Jyeshtha(Me)
    0, 1, 2, 3, 4, 5, 6, 7, 8   # Mula(Ke) ... Revati(Me)
]

# SWE planet IDs
SWE_PLANETS = {
    "Sun": swe.SUN if SWE_AVAILABLE else 0,
    "Moon": swe.MOON if SWE_AVAILABLE else 1,
    "Mars": swe.MARS if SWE_AVAILABLE else 4,
    "Mercury": swe.MERCURY if SWE_AVAILABLE else 2,
    "Jupiter": swe.JUPITER if SWE_AVAILABLE else 5,
    "Venus": swe.VENUS if SWE_AVAILABLE else 3,
    "Saturn": swe.SATURN if SWE_AVAILABLE else 6,
    "Rahu": swe.MEAN_NODE if SWE_AVAILABLE else 11,
}

# Comprehensive Indian cities with coordinates (lat, lon, timezone offset)
CITIES_DB = {
    # Andhra/Telangana
    "karimnagar": (18.4386, 79.1288, 5.5),
    "hyderabad": (17.3850, 78.4867, 5.5),
    "secunderabad": (17.4399, 78.4983, 5.5),
    "warangal": (17.9784, 79.5941, 5.5),
    "nizamabad": (18.6726, 78.0941, 5.5),
    "kurnool": (15.8281, 78.0373, 5.5),
    "guntur": (16.3067, 80.4365, 5.5),
    "vijayawada": (16.5062, 80.6480, 5.5),
    "visakhapatnam": (17.6868, 83.2185, 5.5),
    "vizag": (17.6868, 83.2185, 5.5),
    "nellore": (14.4426, 79.9865, 5.5),
    "tirupati": (13.6288, 79.4192, 5.5),
    "rajahmundry": (17.0005, 81.8040, 5.5),
    "machilipatnam": (16.1720, 81.1380, 5.5),   # Krishna district, AP
    "masulipatnam": (16.1720, 81.1380, 5.5),
    "palakollu": (16.5170, 81.7260, 5.5),        # West Godavari, AP
    "eluru": (16.7107, 81.0952, 5.5),
    "bhimavaram": (16.5449, 81.5213, 5.5),
    "tadepalligudem": (16.8134, 81.5253, 5.5),
    "narsapur": (16.4341, 81.6940, 5.5),
    "kakinada": (16.9891, 82.2475, 5.5),
    "ongole": (15.5057, 80.0499, 5.5),
    "kadapa": (14.4674, 78.8241, 5.5),
    "cuddapah": (14.4674, 78.8241, 5.5),
    "anantapur": (14.6819, 77.6006, 5.5),
    "hindupur": (13.8288, 77.4903, 5.5),
    "chittoor": (13.2172, 79.1003, 5.5),
    "srikakulam": (18.2996, 83.8975, 5.5),
    "vizianagaram": (18.1066, 83.3956, 5.5),
    "tenali": (16.2431, 80.6432, 5.5),
    "bapatla": (15.9085, 80.4671, 5.5),
    "narasaraopet": (16.2347, 80.0494, 5.5),
    "proddatur": (14.7500, 78.5488, 5.5),
    "adoni": (15.6280, 77.2724, 5.5),
    "nandyal": (15.4786, 78.4836, 5.5),
    "hindupur": (13.8288, 77.4903, 5.5),
    "guntakal": (15.1714, 77.3637, 5.5),
    # Tamil Nadu
    "chennai": (13.0827, 80.2707, 5.5),
    "madras": (13.0827, 80.2707, 5.5),
    "coimbatore": (11.0168, 76.9558, 5.5),
    "madurai": (9.9252, 78.1198, 5.5),
    "trichy": (10.7905, 78.7047, 5.5),
    "tiruchirappalli": (10.7905, 78.7047, 5.5),
    "salem": (11.6643, 78.1460, 5.5),
    "tirunelveli": (8.7139, 77.7567, 5.5),
    "vellore": (12.9165, 79.1325, 5.5),
    "pondicherry": (11.9416, 79.8083, 5.5),
    "puducherry": (11.9416, 79.8083, 5.5),
    "palayamkottai": (8.7139, 77.7567, 5.5),   # Tirunelveli district, TN
    "tenkasi": (8.9597, 77.3152, 5.5),
    "kumbakonam": (10.9617, 79.3845, 5.5),
    "thanjavur": (10.7870, 79.1378, 5.5),
    "tanjore": (10.7870, 79.1378, 5.5),
    "erode": (11.3410, 77.7172, 5.5),
    "tiruppur": (11.1085, 77.3411, 5.5),
    "tirupur": (11.1085, 77.3411, 5.5),
    "nagercoil": (8.1783, 77.4119, 5.5),
    "kanyakumari": (8.0883, 77.5385, 5.5),
    "cuddalore": (11.7480, 79.7714, 5.5),
    "nagapattinam": (10.7672, 79.8449, 5.5),
    "dindigul": (10.3624, 77.9695, 5.5),
    "karur": (10.9601, 78.0766, 5.5),
    "hosur": (12.7409, 77.8253, 5.5),
    # Karnataka
    "bangalore": (12.9716, 77.5946, 5.5),
    "bengaluru": (12.9716, 77.5946, 5.5),
    "mysore": (12.2958, 76.6394, 5.5),
    "mysuru": (12.2958, 76.6394, 5.5),
    "mangalore": (12.9141, 74.8560, 5.5),
    "hubli": (15.3647, 75.1240, 5.5),
    "dharwad": (15.4589, 75.0078, 5.5),
    "belgaum": (15.8497, 74.4977, 5.5),
    "bellary": (15.1394, 76.9214, 5.5),
    # Maharashtra
    "mumbai": (19.0760, 72.8777, 5.5),
    "bombay": (19.0760, 72.8777, 5.5),
    "pune": (18.5204, 73.8567, 5.5),
    "nagpur": (21.1458, 79.0882, 5.5),
    "nashik": (19.9975, 73.7898, 5.5),
    "aurangabad": (19.8762, 75.3433, 5.5),
    "solapur": (17.6805, 75.9064, 5.5),
    "kolhapur": (16.7050, 74.2433, 5.5),
    "thane": (19.2183, 72.9781, 5.5),
    "navi mumbai": (19.0330, 73.0297, 5.5),
    # Delhi/NCR
    "delhi": (28.7041, 77.1025, 5.5),
    "new delhi": (28.6139, 77.2090, 5.5),
    "noida": (28.5355, 77.3910, 5.5),
    "gurgaon": (28.4595, 77.0266, 5.5),
    "gurugram": (28.4595, 77.0266, 5.5),
    "faridabad": (28.4089, 77.3178, 5.5),
    # Uttar Pradesh
    "lucknow": (26.8467, 80.9462, 5.5),
    "kanpur": (26.4499, 80.3319, 5.5),
    "agra": (27.1767, 78.0081, 5.5),
    "varanasi": (25.3176, 82.9739, 5.5),
    "banaras": (25.3176, 82.9739, 5.5),
    "benares": (25.3176, 82.9739, 5.5),
    "allahabad": (25.4358, 81.8463, 5.5),
    "prayagraj": (25.4358, 81.8463, 5.5),
    "meerut": (28.9845, 77.7064, 5.5),
    "ghaziabad": (28.6692, 77.4538, 5.5),
    "mathura": (27.4924, 77.6737, 5.5),
    "vrindavan": (27.5745, 77.6976, 5.5),
    "ayodhya": (26.7922, 82.1998, 5.5),
    # West Bengal
    "kolkata": (22.5726, 88.3639, 5.5),
    "calcutta": (22.5726, 88.3639, 5.5),
    "durgapur": (23.5204, 87.3119, 5.5),
    "siliguri": (26.7271, 88.3953, 5.5),
    # Gujarat
    "ahmedabad": (23.0225, 72.5714, 5.5),
    "surat": (21.1702, 72.8311, 5.5),
    "vadodara": (22.3072, 73.1812, 5.5),
    "baroda": (22.3072, 73.1812, 5.5),
    "rajkot": (22.3039, 70.8022, 5.5),
    "gandhinagar": (23.2156, 72.6369, 5.5),
    # Rajasthan
    "jaipur": (26.9124, 75.7873, 5.5),
    "jodhpur": (26.2389, 73.0243, 5.5),
    "udaipur": (24.5854, 73.7125, 5.5),
    "kota": (25.2138, 75.8648, 5.5),
    "bikaner": (28.0229, 73.3119, 5.5),
    "ajmer": (26.4499, 74.6399, 5.5),
    # Madhya Pradesh
    "bhopal": (23.2599, 77.4126, 5.5),
    "indore": (22.7196, 75.8577, 5.5),
    "jabalpur": (23.1815, 79.9864, 5.5),
    "gwalior": (26.2183, 78.1828, 5.5),
    # Bihar/Jharkhand
    "patna": (25.5941, 85.1376, 5.5),
    "ranchi": (23.3441, 85.3096, 5.5),
    "jamshedpur": (22.8046, 86.2029, 5.5),
    "dhanbad": (23.7957, 86.4304, 5.5),
    "muzaffarpur": (26.1197, 85.3910, 5.5),
    "gaya": (24.7955, 85.0002, 5.5),
    # Odisha
    "bhubaneswar": (20.2961, 85.8245, 5.5),
    "cuttack": (20.4625, 85.8830, 5.5),
    "puri": (19.8135, 85.8312, 5.5),
    # Punjab/Haryana
    "chandigarh": (30.7333, 76.7794, 5.5),
    "amritsar": (31.6340, 74.8723, 5.5),
    "ludhiana": (30.9010, 75.8573, 5.5),
    "jalandhar": (31.3260, 75.5762, 5.5),
    "patiala": (30.3398, 76.3869, 5.5),
    # Himachal/Uttarakhand
    "shimla": (31.1048, 77.1734, 5.5),
    "dehradun": (30.3165, 78.0322, 5.5),
    "haridwar": (29.9457, 78.1642, 5.5),
    "rishikesh": (30.0869, 78.2676, 5.5),
    # Assam/NE
    "guwahati": (26.1445, 91.7362, 5.5),
    "dispur": (26.1445, 91.7362, 5.5),
    # Kerala
    "thiruvananthapuram": (8.5241, 76.9366, 5.5),
    "trivandrum": (8.5241, 76.9366, 5.5),
    "kochi": (9.9312, 76.2673, 5.5),
    "cochin": (9.9312, 76.2673, 5.5),
    "kozhikode": (11.2588, 75.7804, 5.5),
    "calicut": (11.2588, 75.7804, 5.5),
    "thrissur": (10.5276, 76.2144, 5.5),
    "palakkad": (10.7867, 76.6548, 5.5),
    # Goa
    "panaji": (15.4909, 73.8278, 5.5),
    "goa": (15.2993, 74.1240, 5.5),
    # International
    "london": (51.5074, -0.1278, 0.0),
    "new york": (40.7128, -74.0060, -5.0),
    "dubai": (25.2048, 55.2708, 4.0),
    "singapore": (1.3521, 103.8198, 8.0),
    "sydney": (-33.8688, 151.2093, 11.0),
    "toronto": (43.6532, -79.3832, -5.0),
    "kuala lumpur": (3.1390, 101.6869, 8.0),
    "colombo": (6.9271, 79.8612, 5.5),
    "kathmandu": (27.7172, 85.3240, 5.75),
    "lahore": (31.5204, 74.3587, 5.0),
    "karachi": (24.8607, 67.0011, 5.0),
}

def _geocode(pob: str) -> tuple:
    """Return (lat, lon, tz_offset) for a place. Falls back to New Delhi."""
    key = pob.lower().strip()
    # Try full match first
    if key in CITIES_DB:
        return CITIES_DB[key]
    # Try partial match (first word or key substring)
    for city, coords in CITIES_DB.items():
        if city in key or key.startswith(city) or key.endswith(city):
            return coords
    # Try first word of the place
    first_word = key.split()[0]
    if first_word in CITIES_DB:
        return CITIES_DB[first_word]
    # Default: India centroid (Nagpur approximate)
    return (21.1458, 79.0882, 5.5)


def _longitude_to_planet_info(lon: float) -> dict:
    """Convert ecliptic longitude to sign, degree, nakshatra, pada."""
    lon = lon % 360
    sign_idx = int(lon) // 30
    degree = lon % 30
    nak_idx = int(lon / (360 / 27))
    nak_idx = min(nak_idx, 26)
    pada = int((lon % (360 / 27)) / (360 / 27 / 4)) + 1
    return {
        "sign": SIGN_NAMES[sign_idx],
        "sign_num": sign_idx + 1,
        "degree": round(degree, 4),
        "nakshatra": NAKSHATRA_NAMES[nak_idx],
        "pada": min(pada, 4),
        "longitude": round(lon, 4)
    }


def _fractional_years_to_date(birth_date, fractional_years: float) -> str:
    """Convert fractional years from birth to a calendar month string YYYY-MM."""
    from datetime import timedelta
    try:
        delta_days = fractional_years * 365.25
        result = birth_date + timedelta(days=delta_days)
        return f"{result.year:04d}-{result.month:02d}"
    except Exception:
        return "unknown"


def _compute_dasha(moon_longitude: float, dob: str) -> dict:
    """Compute Vimshottari Dasha based on Moon's nakshatra at birth.
    Returns active mahadasha and actual current antardasha with calendar-precise dates.
    """
    from datetime import date, timedelta

    nak_span = 360.0 / 27
    nak_idx = min(int(moon_longitude / nak_span), 26)
    dasha_lord_idx = NAKSHATRA_DASHA_LORD[nak_idx]

    # How far through the nakshatra is the Moon? (0.0 = start, 1.0 = end)
    pos_in_nak = (moon_longitude % nak_span) / nak_span

    # Remaining fraction of the birth-dasha (years from birth when it ends)
    remaining_at_birth = (1.0 - pos_in_nak) * DASHA_YEARS[dasha_lord_idx]

    # Parse birth date
    try:
        parts = dob.split("-")
        birth_date = date(int(parts[0]), int(parts[1]), int(parts[2]))
    except Exception:
        birth_date = date(1988, 1, 1)

    today = date(2026, 3, 22)  # fixed reference point
    days_alive = (today - birth_date).days
    years_alive = days_alive / 365.25

    # Build mahadasha segments: (lord_idx, years_from_birth_start, years_from_birth_end)
    segments = []
    t = 0.0
    cur_idx = dasha_lord_idx
    seg_years = remaining_at_birth
    while t < years_alive + 40:
        segments.append((cur_idx, t, t + seg_years))
        t += seg_years
        cur_idx = (cur_idx + 1) % 9
        seg_years = DASHA_YEARS[cur_idx]

    # Find active mahadasha
    active_seg = segments[0]
    for seg in segments:
        if seg[1] <= years_alive < seg[2]:
            active_seg = seg
            break

    maha_idx = active_seg[0]
    maha_start_str = _fractional_years_to_date(birth_date, active_seg[1])
    maha_end_str   = _fractional_years_to_date(birth_date, active_seg[2])
    maha_years = DASHA_YEARS[maha_idx]

    # Compute antardasha within the active mahadasha
    # Antardasha sequence starts with the mahadasha lord itself
    # Duration formula: (maha_years × antar_planet_years) / 120
    years_into_maha = years_alive - active_seg[1]
    antar_t = 0.0
    antar_idx = maha_idx  # antardasha sequence starts from mahadasha lord
    active_antar_lord = DASHA_LORDS[antar_idx]
    active_antar_start = maha_start_str
    active_antar_end = maha_end_str

    for _ in range(9):
        antar_dur = (maha_years * DASHA_YEARS[antar_idx]) / 120.0
        antar_end_t = antar_t + antar_dur
        if antar_t <= years_into_maha < antar_end_t:
            active_antar_lord = DASHA_LORDS[antar_idx]
            active_antar_start = _fractional_years_to_date(birth_date, active_seg[1] + antar_t)
            active_antar_end   = _fractional_years_to_date(birth_date, active_seg[1] + antar_end_t)
            break
        antar_t = antar_end_t
        antar_idx = (antar_idx + 1) % 9

    return {
        "maha_dasha": DASHA_LORDS[maha_idx],
        "start": maha_start_str,
        "end":   maha_end_str,
        "antar_dasha": active_antar_lord,
        "antar_start": active_antar_start,
        "antar_end":   active_antar_end,
    }


def _identify_yogas(planet_positions: dict, houses: dict) -> list:
    yogas = []
    moon = planet_positions.get("Moon", {})
    jupiter = planet_positions.get("Jupiter", {})
    venus = planet_positions.get("Venus", {})
    mars = planet_positions.get("Mars", {})
    mercury = planet_positions.get("Mercury", {})
    saturn = planet_positions.get("Saturn", {})
    sun = planet_positions.get("Sun", {})

    # Gaja-Kesari: Jupiter in kendra (1,4,7,10) from Moon
    if jupiter.get("sign_num") and moon.get("sign_num"):
        diff = (jupiter["sign_num"] - moon["sign_num"]) % 12
        if diff in [0, 3, 6, 9]:
            yogas.append({"name": "Gaja-Kesari", "strength": "strong", "houses": [moon["sign_num"], jupiter["sign_num"]]})

    # Hamsa: Jupiter in its own sign or exaltation (Sagittarius, Pisces, Cancer) in kendra
    if jupiter.get("sign_num") in [3, 9, 12]:
        for h in [1, 4, 7, 10]:
            if houses.get(h, {}).get("sign") == jupiter.get("sign"):
                yogas.append({"name": "Hamsa", "strength": "strong"})
                break

    # Malavya: Venus in Taurus, Libra, or Pisces in kendra
    if venus.get("sign_num") in [2, 7, 12]:
        for h in [1, 4, 7, 10]:
            if houses.get(h, {}).get("sign") == venus.get("sign"):
                yogas.append({"name": "Malavya", "strength": "strong"})
                break

    # Ruchaka: Mars in Aries, Scorpio, or Capricorn in kendra
    if mars.get("sign_num") in [1, 8, 10]:
        for h in [1, 4, 7, 10]:
            if houses.get(h, {}).get("sign") == mars.get("sign"):
                yogas.append({"name": "Ruchaka", "strength": "strong"})
                break

    # Budha-Aditya (Nipuna): Sun and Mercury in same sign
    if sun.get("sign_num") and mercury.get("sign_num") and sun["sign_num"] == mercury["sign_num"]:
        yogas.append({"name": "Budha-Aditya", "strength": "moderate"})

    # Shasha: Saturn in Capricorn, Aquarius, or Libra in kendra
    if saturn.get("sign_num") in [7, 10, 11]:
        for h in [1, 4, 7, 10]:
            if houses.get(h, {}).get("sign") == saturn.get("sign"):
                yogas.append({"name": "Shasha", "strength": "strong"})
                break

    if not yogas:
        yogas.append({"name": "Nipuna", "strength": "moderate"})

    return yogas


def _compute_ashtakavarga(planet_positions: dict) -> dict:
    """Simplified Ashtakavarga based on actual positions."""
    result = {}
    lagna_sign = planet_positions.get("Lagna", {}).get("sign_num", 1)
    for pname in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
        house_scores = {}
        for h in range(1, 13):
            # Base score 4, adjusted by planet relationships
            score = 4
            if planet_positions.get(pname, {}).get("sign_num") == ((lagna_sign + h - 2) % 12 + 1):
                score += 2
            house_scores[f"house_{h}"] = score
        result[pname] = house_scores
    return result


def _compute_shadbala(planet_positions: dict) -> dict:
    """Simplified Shadbala based on sign strength."""
    EXALTATION = {"Sun": 1, "Moon": 2, "Mars": 10, "Mercury": 6, "Jupiter": 4, "Venus": 12, "Saturn": 7}
    DEBILITATION = {"Sun": 7, "Moon": 8, "Mars": 4, "Mercury": 12, "Jupiter": 10, "Venus": 6, "Saturn": 1}
    result = {}
    for pname, pdata in planet_positions.items():
        if pname == "Lagna":
            continue
        sn = pdata.get("sign_num", 1)
        base = 100.0
        if EXALTATION.get(pname) == sn:
            base = 160.0
        elif DEBILITATION.get(pname) == sn:
            base = 60.0
        result[pname] = base
    return result


def _assign_houses(lagna_sign_num: int, planet_positions: dict) -> dict:
    houses = {}
    for i in range(1, 13):
        sign_idx = (lagna_sign_num - 1 + i - 1) % 12
        houses[i] = {"sign": SIGN_NAMES[sign_idx], "planets": []}
    for planet, data in planet_positions.items():
        if planet == "Lagna":
            data["house"] = 1
            continue
        sign_num = data.get("sign_num", 1)
        house_num = ((sign_num - lagna_sign_num) % 12) + 1
        data["house"] = house_num  # write house number back into planet dict
        if house_num in houses:
            houses[house_num]["planets"].append(planet)
    return houses


def compute_chart(dob: str, tob: str, pob: str, ayanamsha: str = "Lahiri") -> dict:
    """Compute full Vedic chart digest using Swiss Ephemeris."""
    if SWE_AVAILABLE:
        return _compute_with_swe(dob, tob, pob, ayanamsha)
    else:
        return _compute_demo_chart(dob, tob, pob)


def _compute_with_swe(dob: str, tob: str, pob: str, ayanamsha: str) -> dict:
    try:
        # Parse birth time
        for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"]:
            try:
                dt = datetime.strptime(f"{dob} {tob}", fmt)
                break
            except ValueError:
                continue

        # Geocode the place
        lat, lon, tz_offset = _geocode(pob)

        # Convert local time to UT
        hour_local = dt.hour + dt.minute / 60.0 + getattr(dt, 'second', 0) / 3600.0
        hour_ut = hour_local - tz_offset

        # Handle day rollover
        year, month, day = dt.year, dt.month, dt.day
        if hour_ut < 0:
            hour_ut += 24
            day -= 1
        elif hour_ut >= 24:
            hour_ut -= 24
            day += 1

        # Julian Day Number in UT
        jd_ut = swe.julday(year, month, day, hour_ut)

        # Set ayanamsha
        AYANAMSHA_MAP = {
            "Lahiri": swe.SIDM_LAHIRI,
            "Raman": swe.SIDM_RAMAN,
            "KP": swe.SIDM_KRISHNAMURTI,
        }
        sid_mode = AYANAMSHA_MAP.get(ayanamsha, swe.SIDM_LAHIRI)
        swe.set_sid_mode(sid_mode, 0, 0)
        flags = swe.FLG_SIDEREAL | swe.FLG_SPEED

        # Compute planet positions
        planet_positions = {}
        for pname, pid in SWE_PLANETS.items():
            xx, ret = swe.calc_ut(jd_ut, pid, flags)
            lon_p = xx[0]
            if pname == "Rahu":
                # Swiss Ephemeris gives True/Mean North Node
                planet_positions["Rahu"] = _longitude_to_planet_info(lon_p)
                ketu_lon = (lon_p + 180) % 360
                planet_positions["Ketu"] = _longitude_to_planet_info(ketu_lon)
            else:
                planet_positions[pname] = _longitude_to_planet_info(lon_p)

        # Assign dignity to each planet
        EXALT_SIGN = {"Sun":"Aries","Moon":"Taurus","Mars":"Capricorn","Mercury":"Virgo",
                      "Jupiter":"Cancer","Venus":"Pisces","Saturn":"Libra"}
        DEBIL_SIGN = {"Sun":"Libra","Moon":"Scorpio","Mars":"Cancer","Mercury":"Pisces",
                      "Jupiter":"Capricorn","Venus":"Virgo","Saturn":"Aries"}
        OWN_SIGNS = {"Sun":["Leo"],"Moon":["Cancer"],"Mars":["Aries","Scorpio"],
                     "Mercury":["Gemini","Virgo"],"Jupiter":["Sagittarius","Pisces"],
                     "Venus":["Taurus","Libra"],"Saturn":["Capricorn","Aquarius"],
                     "Rahu":[],"Ketu":[]}
        MOOLATRIKONA = {"Sun":"Leo","Moon":"Taurus","Mars":"Aries","Mercury":"Virgo",
                        "Jupiter":"Sagittarius","Venus":"Libra","Saturn":"Aquarius"}
        MT_DEGREE_RANGES = {"Sun":(0,20),"Moon":(4,30),"Mars":(0,12),"Mercury":(16,20),
                             "Jupiter":(0,10),"Venus":(0,15),"Saturn":(0,20)}
        for pname, pdata in planet_positions.items():
            if pname in ("Lagna", "Rahu", "Ketu"):
                pdata["dignity"] = ""
                continue
            sign = pdata.get("sign", "")
            deg = pdata.get("degree", 0)
            if sign == EXALT_SIGN.get(pname):
                pdata["dignity"] = "exalted"
            elif sign == DEBIL_SIGN.get(pname):
                pdata["dignity"] = "debilitated"
            elif sign in OWN_SIGNS.get(pname, []):
                mt_sign = MOOLATRIKONA.get(pname)
                mt_range = MT_DEGREE_RANGES.get(pname, (0, 30))
                if sign == mt_sign and mt_range[0] <= deg <= mt_range[1]:
                    pdata["dignity"] = "moolatrikona"
                else:
                    pdata["dignity"] = "own"
            else:
                pdata["dignity"] = ""
        planet_positions["Rahu"]["dignity"] = ""
        planet_positions["Ketu"]["dignity"] = ""

        # Compute Lagna (Ascendant)
        cusps, ascmc = swe.houses_ex(jd_ut, lat, lon, b'P', swe.FLG_SIDEREAL)
        lagna_lon = ascmc[0]
        lagna_info = _longitude_to_planet_info(lagna_lon)
        planet_positions["Lagna"] = lagna_info

        lagna_sign_num = lagna_info["sign_num"]
        houses = _assign_houses(lagna_sign_num, planet_positions)
        moon_lon = planet_positions.get("Moon", {}).get("longitude", 0)
        dasha = _compute_dasha(moon_lon, dob)
        yogas = _identify_yogas(planet_positions, houses)

        return {
            "lagna": lagna_info["sign"],
            "lagna_degree": lagna_info["degree"],
            "lagna_nakshatra": lagna_info["nakshatra"],
            "nakshatra": planet_positions.get("Moon", {}).get("nakshatra", "Rohini"),
            "nakshatra_pada": planet_positions.get("Moon", {}).get("pada", 2),
            "planets": planet_positions,
            "houses": houses,
            "active_dasha": dasha,
            "yogas": yogas,
            "ashtakavarga": _compute_ashtakavarga(planet_positions),
            "shadbala": _compute_shadbala(planet_positions),
            "geocoded": {"lat": lat, "lon": lon, "tz": tz_offset},
            "reliability_score": 0.92
        }
    except Exception as e:
        print(f"SWE chart error: {e}")
        import traceback; traceback.print_exc()
        return _compute_demo_chart(dob, tob, pob)


def _compute_demo_chart(dob: str, tob: str, pob: str) -> dict:
    """Fallback deterministic demo chart when Swiss Ephemeris unavailable."""
    seed = int(hashlib.md5(f"{dob}{tob}{pob}".encode()).hexdigest()[:8], 16)
    import random
    rng = random.Random(seed)
    lagna_idx = rng.randint(0, 11)
    lagna_sign = SIGN_NAMES[lagna_idx]

    planets = {}
    planet_order = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    for p_name in planet_order:
        sign_idx = rng.randint(0, 11)
        degree = round(rng.uniform(0, 30), 2)
        nak_idx = int((sign_idx * 30 + degree) / (360 / 27))
        planets[p_name] = {
            "sign": SIGN_NAMES[sign_idx],
            "sign_num": sign_idx + 1,
            "degree": degree,
            "nakshatra": NAKSHATRA_NAMES[min(nak_idx, 26)],
            "pada": rng.randint(1, 4),
            "longitude": round(sign_idx * 30 + degree, 4)
        }
    planets["Lagna"] = {"sign": lagna_sign, "sign_num": lagna_idx + 1, "degree": round(rng.uniform(0, 30), 2),
                         "longitude": round(lagna_idx * 30 + rng.uniform(0, 30), 4)}

    houses = _assign_houses(lagna_idx + 1, planets)
    moon_lon = planets.get("Moon", {}).get("longitude", 0)
    dasha = _compute_dasha(moon_lon, dob)
    yogas = _identify_yogas(planets, houses)

    return {
        "lagna": lagna_sign,
        "lagna_degree": planets["Lagna"]["degree"],
        "nakshatra": planets.get("Moon", {}).get("nakshatra", "Rohini"),
        "nakshatra_pada": planets.get("Moon", {}).get("pada", 2),
        "planets": planets,
        "houses": houses,
        "active_dasha": dasha,
        "yogas": yogas,
        "ashtakavarga": _compute_ashtakavarga(planets),
        "shadbala": _compute_shadbala(planets),
        "reliability_score": 0.50
    }


def generate_south_indian_svg(chart_digest: dict) -> str:
    """Generate a correct South Indian style chart SVG with fixed sign positions."""
    planets = chart_digest.get("planets", {})
    lagna_sign_num = chart_digest.get("planets", {}).get("Lagna", {}).get("sign_num")
    if not lagna_sign_num:
        lagna_name = chart_digest.get("lagna", "Aries")
        lagna_sign_num = (SIGN_NAMES.index(lagna_name) + 1) if lagna_name in SIGN_NAMES else 1

    # South Indian chart: fixed grid positions by sign number (1=Aries..12=Pisces)
    # (col, row) -> sign_number
    #  (0,0)=Pis  (1,0)=Ari  (2,0)=Tau  (3,0)=Gem
    #  (0,1)=Aqu  [center]   [center]   (3,1)=Can
    #  (0,2)=Cap  [center]   [center]   (3,2)=Leo
    #  (0,3)=Sag  (1,3)=Sco  (2,3)=Lib  (3,3)=Vir
    FIXED_LAYOUT = {
        (0, 0): 12, (1, 0): 1,  (2, 0): 2,  (3, 0): 3,
        (0, 1): 11,                           (3, 1): 4,
        (0, 2): 10,                           (3, 2): 5,
        (0, 3): 9,  (1, 3): 8,  (2, 3): 7,  (3, 3): 6,
    }

    # Build sign → planets mapping from planet data
    sign_planets: dict = {i: [] for i in range(1, 13)}
    planet_colors = {
        "Sun": "#fbbf24", "Moon": "#e2e8f0", "Mars": "#ef4444", "Mercury": "#34d399",
        "Jupiter": "#a78bfa", "Venus": "#f472b6", "Saturn": "#94a3b8",
        "Rahu": "#6366f1", "Ketu": "#fb923c"
    }
    for pname, pdata in planets.items():
        if pname == "Lagna":
            continue
        sn = pdata.get("sign_num")
        if sn and 1 <= sn <= 12:
            sign_planets[sn].append(pname)

    SIZE = 400
    CELL = SIZE // 4

    svg_parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">']
    svg_parts.append('<rect width="100%" height="100%" fill="#0F0F1A" rx="8"/>')

    # Diagonal lines for center diamond
    svg_parts.append(f'<line x1="0" y1="0" x2="{SIZE}" y2="{SIZE}" stroke="#1e293b" stroke-width="1"/>')
    svg_parts.append(f'<line x1="{SIZE}" y1="0" x2="0" y2="{SIZE}" stroke="#1e293b" stroke-width="1"/>')
    svg_parts.append(f'<line x1="{CELL}" y1="0" x2="0" y2="{CELL}" stroke="#1e293b" stroke-width="0.5"/>')
    svg_parts.append(f'<line x1="{SIZE-CELL}" y1="0" x2="{SIZE}" y2="{CELL}" stroke="#1e293b" stroke-width="0.5"/>')
    svg_parts.append(f'<line x1="0" y1="{SIZE-CELL}" x2="{CELL}" y2="{SIZE}" stroke="#1e293b" stroke-width="0.5"/>')
    svg_parts.append(f'<line x1="{SIZE}" y1="{SIZE-CELL}" x2="{SIZE-CELL}" y2="{SIZE}" stroke="#1e293b" stroke-width="0.5"/>')

    for (col, row), sign_num in FIXED_LAYOUT.items():
        x, y = col * CELL, row * CELL
        is_lagna = (sign_num == lagna_sign_num)
        fill = "#1e1040" if is_lagna else "#1a1a2e"
        stroke = "#f59e0b" if is_lagna else "#334155"
        stroke_w = "2" if is_lagna else "1.5"
        sign_name = SIGN_NAMES[sign_num - 1]

        svg_parts.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>')
        svg_parts.append(f'<text x="{x+5}" y="{y+14}" font-family="monospace" font-size="9" fill="#475569">{sign_name[:3]}</text>')

        if is_lagna:
            svg_parts.append(f'<text x="{x+CELL-22}" y="{y+14}" font-family="monospace" font-size="9" fill="#f59e0b" font-weight="bold">Lg</text>')

        cell_planets = sign_planets.get(sign_num, [])
        for pi, pname in enumerate(cell_planets):
            px = x + 6 + (pi % 2) * 46
            py = y + 28 + (pi // 2) * 16
            color = planet_colors.get(pname, "#94a3b8")
            abbr = pname[:2]
            svg_parts.append(f'<text x="{px}" y="{py}" font-family="monospace" font-size="11" fill="{color}" font-weight="700">{abbr}</text>')

    # Center label
    cx, cy = SIZE // 2, SIZE // 2
    svg_parts.append(f'<text x="{cx}" y="{cy - 6}" text-anchor="middle" font-family="monospace" font-size="10" fill="#334155">JyotishAI</text>')
    svg_parts.append(f'<text x="{cx}" y="{cy + 10}" text-anchor="middle" font-family="monospace" font-size="9" fill="#1e3a5f">South Indian</text>')

    svg_parts.append('</svg>')
    return "".join(svg_parts)
