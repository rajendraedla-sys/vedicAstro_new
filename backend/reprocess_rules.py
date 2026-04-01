"""
Re-process the 16k extracted rules to fix planet detection.
The original extraction missed many planet mentions in the text.
"""

import json
import re
from pathlib import Path

# Planet patterns
PLANETS = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
PLANET_ALIASES = {
    'surya': 'Sun', 'ravi': 'Sun', 'aditya': 'Sun',
    'chandra': 'Moon', 'soma': 'Moon',
    'mangal': 'Mars', 'kuja': 'Mars', 'bhauma': 'Mars', 'angaraka': 'Mars',
    'budha': 'Mercury', 'budh': 'Mercury',
    'guru': 'Jupiter', 'brihaspati': 'Jupiter', 'devaguru': 'Jupiter',
    'shukra': 'Venus', 'sukra': 'Venus',
    'shani': 'Saturn', 'sani': 'Saturn',
    'rahu': 'Rahu', 'dragon head': 'Rahu',
    'ketu': 'Ketu', 'dragon tail': 'Ketu'
}

# House patterns
HOUSE_PATTERNS = [
    r'(\d+)(?:st|nd|rd|th)\s*(?:house|bhava)',
    r'house\s*(\d+)',
    r'bhava\s*(\d+)',
    r'(\d+)(?:st|nd|rd|th)\s*bhava'
]

def extract_planets_from_text(text: str) -> list:
    """Extract planet names from text."""
    found = set()
    text_lower = text.lower()

    # Check for planet names
    for planet in PLANETS:
        if planet.lower() in text_lower:
            found.add(planet)

    # Check for aliases
    for alias, planet in PLANET_ALIASES.items():
        if alias in text_lower:
            found.add(planet)

    return list(found)

def extract_houses_from_text(text: str) -> list:
    """Extract house numbers from text."""
    found = set()

    for pattern in HOUSE_PATTERNS:
        matches = re.findall(pattern, text, re.I)
        for m in matches:
            try:
                house = int(m)
                if 1 <= house <= 12:
                    found.add(house)
            except:
                pass

    return list(found)

def reprocess_rules():
    """Re-process all extracted rules to fix planet/house detection."""

    rules_path = Path(__file__).parent / "extracted_knowledge" / "extracted_rules.json"

    with open(rules_path, 'r', encoding='utf-8') as f:
        rules = json.load(f)

    print(f"Processing {len(rules)} rules...")

    fixed_count = 0
    new_planet_house_rules = 0

    for rule in rules:
        raw_text = rule.get('raw_text', '')

        # Re-extract planets
        detected_planets = extract_planets_from_text(raw_text)
        existing_planets = rule.get('planets_involved', [])

        # Merge with existing (don't lose what was already detected)
        all_planets = list(set(existing_planets + detected_planets))
        if len(all_planets) > len(existing_planets):
            rule['planets_involved'] = all_planets
            fixed_count += 1

        # Re-extract houses
        detected_houses = extract_houses_from_text(raw_text)
        existing_houses = rule.get('houses_involved', [])

        all_houses = list(set(existing_houses + detected_houses))
        if len(all_houses) > len(existing_houses):
            rule['houses_involved'] = all_houses
            fixed_count += 1

        # Count rules that now have both
        if rule.get('planets_involved') and rule.get('houses_involved'):
            new_planet_house_rules += 1

    # Save updated rules
    with open(rules_path, 'w', encoding='utf-8') as f:
        json.dump(rules, f, indent=2, ensure_ascii=False)

    print(f"Fixed {fixed_count} rules with improved detection")
    print(f"Rules with BOTH planets and houses: {new_planet_house_rules}")

    # Verify
    has_both = 0
    for r in rules:
        if r.get('planets_involved') and r.get('houses_involved') and len(r.get('result', '')) > 20:
            has_both += 1

    print(f"High-quality planet-house rules: {has_both}")

    return rules

if __name__ == "__main__":
    reprocess_rules()
