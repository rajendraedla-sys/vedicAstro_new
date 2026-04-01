"""27 Nakshatras with meanings, deities, and significations for LLM context."""

NAKSHATRA_MEANINGS = {
    "Ashwini": {"deity": "Ashwini Kumaras", "ruler": "Ketu", "meaning": "the horse-headed healers", "quality": "swift action, healing, new beginnings, medical ability"},
    "Bharani": {"deity": "Yama", "ruler": "Venus", "meaning": "the bearer", "quality": "transformation, endurance, creativity, moral restraint"},
    "Krittika": {"deity": "Agni", "ruler": "Sun", "meaning": "the cutter", "quality": "purification, sharp intellect, authority, determination"},
    "Rohini": {"deity": "Brahma", "ruler": "Moon", "meaning": "the red one", "quality": "fertility, growth, beauty, material abundance, creative stability"},
    "Mrigashira": {"deity": "Soma", "ruler": "Mars", "meaning": "the deer's head", "quality": "searching, curiosity, gentle pursuit, research orientation"},
    "Ardra": {"deity": "Rudra", "ruler": "Rahu", "meaning": "the moist one", "quality": "destruction and renewal, storms, intensity, transformation through pain"},
    "Punarvasu": {"deity": "Aditi", "ruler": "Jupiter", "meaning": "return of light", "quality": "renewal, restoration, optimism, wisdom after difficulty"},
    "Pushya": {"deity": "Brihaspati", "ruler": "Saturn", "meaning": "the nourisher", "quality": "most auspicious, nourishment, prosperity, spiritual growth, benevolence"},
    "Ashlesha": {"deity": "Nagas", "ruler": "Mercury", "meaning": "the embracer", "quality": "mystical wisdom, hypnotic, cunning, deep psychological insight"},
    "Magha": {"deity": "Pitris", "ruler": "Ketu", "meaning": "the great one", "quality": "royal authority, ancestral power, legacy, honor, throne"},
    "Purva Phalguni": {"deity": "Bhaga", "ruler": "Venus", "meaning": "the former red one", "quality": "luxury, romance, creativity, marital bliss, relaxation"},
    "Uttara Phalguni": {"deity": "Aryaman", "ruler": "Sun", "meaning": "the latter red one", "quality": "contracts, partnerships, patronage, helpfulness, leadership"},
    "Hasta": {"deity": "Savitar", "ruler": "Moon", "meaning": "the hand", "quality": "skill, craftsmanship, dexterity, manifesting, practical intelligence"},
    "Chitra": {"deity": "Tvashtar", "ruler": "Mars", "meaning": "the brilliant one", "quality": "artistry, architecture, beauty creation, jewel-like precision"},
    "Swati": {"deity": "Vayu", "ruler": "Rahu", "meaning": "the independent one", "quality": "independence, adaptability, trade, diplomacy, self-reliance"},
    "Vishakha": {"deity": "Indra-Agni", "ruler": "Jupiter", "meaning": "the forked branch", "quality": "ambition and determination that does not give up, goal-focused, competitive triumph"},
    "Anuradha": {"deity": "Mitra", "ruler": "Saturn", "meaning": "the follower of Radha", "quality": "devotion, friendship, organizations, success in foreign lands"},
    "Jyeshtha": {"deity": "Indra", "ruler": "Mercury", "meaning": "the eldest", "quality": "seniority, protective power, occult, chief among peers"},
    "Mula": {"deity": "Nirriti", "ruler": "Ketu", "meaning": "the root", "quality": "uprooting, investigation, getting to the bottom, research, destruction of illusion"},
    "Purva Ashadha": {"deity": "Apas", "ruler": "Venus", "meaning": "the former invincible", "quality": "invigoration, purification, declaration of truth, philosophical debate"},
    "Uttara Ashadha": {"deity": "Vishvedevas", "ruler": "Sun", "meaning": "the latter invincible", "quality": "final victory, unchallengeable, leadership, universal principles"},
    "Shravana": {"deity": "Vishnu", "ruler": "Moon", "meaning": "the listener", "quality": "learning through listening, knowledge preservation, connection, media"},
    "Dhanishtha": {"deity": "Vasus", "ruler": "Mars", "meaning": "the most wealthy", "quality": "wealth, musical rhythm, group wealth, property, fame through merit"},
    "Shatabhisha": {"deity": "Varuna", "ruler": "Rahu", "meaning": "hundred healers", "quality": "healing, secrecy, solitude, veiling, technology, alternative medicine"},
    "Purva Bhadrapada": {"deity": "Aja Ekapada", "ruler": "Jupiter", "meaning": "the former lucky feet", "quality": "transformative fire, spiritual warrior, severe penance, radical change"},
    "Uttara Bhadrapada": {"deity": "Ahirbudhnya", "ruler": "Saturn", "meaning": "the latter lucky feet", "quality": "deep ocean wisdom, kundalini, mystical depth, compassionate service"},
    "Revati": {"deity": "Pushan", "ruler": "Mercury", "meaning": "the wealthy one", "quality": "nourishment, safe journeys, abundance, the final completion, spiritual wealth"},
}

def get_nakshatra_meaning(name: str) -> dict:
    """Get meaning for a nakshatra. Handles partial matches."""
    if not name:
        return {}
    # Exact match
    if name in NAKSHATRA_MEANINGS:
        return NAKSHATRA_MEANINGS[name]
    # Partial match
    name_lower = name.lower()
    for nak, data in NAKSHATRA_MEANINGS.items():
        if nak.lower().startswith(name_lower) or name_lower.startswith(nak.lower().split()[0]):
            return data
    return {}


def format_planet_with_nakshatra(planet: str, nakshatra: str) -> str:
    """Format planet + nakshatra meaning for LLM context."""
    meaning = get_nakshatra_meaning(nakshatra)
    if not meaning:
        return ""
    return f"{planet} in {nakshatra} ({meaning['meaning']}): {meaning['quality']}"
