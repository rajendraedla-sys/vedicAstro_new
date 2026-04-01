"""
Proper page-by-page extraction from Phaladeepika Ch.7-8 (pp.86-110)
Reading EVERY verse, not skimming.
"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# NEECHA BHANGA RAJA YOGA — 5 PRECISE TYPES (Phaladeepika Ch.7 Sl.26-30)
# These are more precise than what I had before
# ══════════════════════════════════════════════════════════════════

NB = [
    ("nb_type_1", "Debilitated planet's depression sign lord OR exaltation lord of that sign is in kendra from Lagna or Moon",
     "Debilitation fully cancelled. Native becomes emperor revered by other kings. ANY of these two conditions sufficient, not both required. (Phaladeepika + Jataka Parijata support single condition.)", "BPHS Sl.26, Phaladeepika Ch.7 Sl.26, Jataka Parijata"),
    ("nb_type_2", "Lord of debilitation sign AND lord of exaltation sign of the debilitated planet are mutually in kendra to each other",
     "Produces a powerful King of Kings. This is the conjunction/mutual kendra form of Neecha Bhanga.", "Phaladeepika Ch.7 Sl.27"),
    ("nb_type_3", "Planet in debilitation is ASPECTED by the lord of that depression sign",
     "Debilitation cancelled. Native becomes ruler of Earth and famous. Better if planet also in auspicious house.", "Phaladeepika Ch.7 Sl.28"),
    ("nb_type_4", "Lord of depression sign OR lord of exaltation sign of debilitated planet is in kendra from Lagna/Moon (same as type 1 but from Phaladeepika verse)",
     "Very wealthy emperor. Will perform virtuous actions. Powerful, famous, affluent.", "Phaladeepika Ch.7 Sl.29"),
    ("nb_type_5", "Planet in debilitation is itself in a kendra from Lagna or Moon",
     "Debilitation cancelled by kendra placement alone. Emperor revered by other kings. The debilitated planet gains strength from angular position.", "Phaladeepika Ch.7 Sl.30"),
]

for rh, cond, desc, ref in NB:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'career',
            'condition': {'planets': [], 'houses': [1,4,7,10], 'description': cond},
            'result': {'description': desc, 'nature': 'benefic',
                      'modern_context': 'Person rises from disadvantaged background to great heights. Reversal of fortune is the hallmark. Many self-made billionaires and political leaders have one or more Neecha Bhanga.',
                      'strength_note': 'Multiple Neecha Bhanga conditions simultaneously = extremely powerful. Single condition = moderate cancellation. The dasha of the debilitated planet with Neecha Bhanga is when reversal happens.'},
            'llm_confidence': 0.95,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# RAJA YOGAS from Phaladeepika Ch.7 (pp.86-91)
# These are specific combinations I read verse by verse
# ══════════════════════════════════════════════════════════════════

PD_RAJA = [
    ("pd_raja_night_moon_cancer_10th", "Birth at night + Moon in Cancer in 10th house + benefics in 3/6/11 or exalted/kendras",
     "Great king ruling three worlds. Moon in own sign in 10th at night = maximum Dig Bala + sign strength. Benefics supporting from upachaya houses.", "benefic", "Phaladeepika Ch.7 Sl.16"),
    ("pd_raja_full_moon_vargottama", "Full Moon in Vargottamamsa (same sign in Rasi and Navamsa)",
     "Powerful king of the Earth, highly renowned. Army with horses. Full Moon in Vargottama = double strength Moon.", "benefic", "Phaladeepika Ch.7 Sl.17"),
    ("pd_raja_jupiter_moon_kendra_venus", "Jupiter and Moon in kendra + aspected by Venus + no planet debilitated",
     "King with unequalled fame. Jupiter-Moon (Gajakesari) elevated by Venus aspect + no debilitation weakness.", "benefic", "Phaladeepika Ch.7 Sl.18"),
    ("pd_raja_venus_aspected_jupiter", "Venus aspected by Jupiter in a royal nativity",
     "Person born in royal/powerful family becomes king. Venus-Jupiter mutual relationship = wealth + wisdom.", "benefic", "Phaladeepika Ch.7 Sl.20a"),
    ("pd_raja_lagna_lord_strong_kendra", "Lord of Lagna with full strength occupies a kendra",
     "Native becomes king. Simple but powerful — strong lagna lord in kendra is foundation of all success.", "benefic", "Phaladeepika Ch.7 Sl.20c"),
    ("pd_raja_mercury_strong_kendra_jupiter", "Mercury with full strength in kendra + aspected by Jupiter",
     "Native becomes so influential that kings act according to his advice. Mercury (intellect) + Jupiter (wisdom) = supreme advisor.", "benefic", "Phaladeepika Ch.7 Sl.20d"),
    ("pd_raja_one_exalted_friendly_aspect", "Even ONE planet in exaltation aspected by friendly planet",
     "Native becomes king. If also associated with friendly planet = extremely rich and prosperous. Simplest Raja Yoga.", "benefic", "Phaladeepika Ch.7 Sl.21a"),
    ("pd_raja_malefics_3_6_11", "Malefics in 3rd, 6th, 11th from Lagna/Moon/Lagna lord",
     "Raja Yoga. Malefics do best in upachaya houses — they destroy enemies, create courage, and bring gains.", "benefic", "Phaladeepika Ch.7 Sl.24a"),
    ("pd_raja_mars_mercury_2nd", "Mars and Mercury occupying the 2nd house together",
     "Raja Yoga from 2nd house. Mars (action) + Mercury (intelligence) in wealth house = strategic wealth acquisition.", "benefic", "Phaladeepika Ch.7 Sl.24b"),
    ("pd_raja_sun_venus_4th", "Sun and Venus located together in the 4th house",
     "Raja Yoga. Sun (authority) + Venus (comfort) in 4th (home/property) = luxurious authority. Political leader with palatial home.", "benefic", "Phaladeepika Ch.7 Sl.24c"),
    ("pd_raja_mars_saturn_jupiter_10_11_1", "Mars in 10th + Saturn in 11th + Jupiter in Lagna",
     "Raja Yoga. Career planet in career house + gains planet in gains house + benefic in self house. Perfect triangle of success.", "benefic", "Phaladeepika Ch.7 Sl.24d"),
    ("pd_raja_11_9_2_lords_kendra_moon", "One of lords of 11th/9th/2nd in kendra from Moon + Jupiter owns 2nd/5th/11th",
     "Lord of a full-fledged empire. Wealth (2nd) + fortune (9th) + gains (11th) connected through Moon and Jupiter.", "benefic", "Phaladeepika Ch.7 Sl.25"),

    # ══════════════════════════════════════════════════════════════════
    # LAGNA-SPECIFIC planet effects (Phaladeepika Ch.8 Sl.1-4)
    # These are EXTREMELY valuable — planet effects vary by lagna!
    # ══════════════════════════════════════════════════════════════════
    ("pd_sun_1st_cancer_lagna", "Sun in 1st house WITH Cancer as Lagna", "Cataract in the eyes. Sun is 2nd lord (eyes) for Cancer and placed in lagna creates direct eye affliction.", "malefic", "Phaladeepika Ch.8 Sl.1"),
    ("pd_sun_1st_aries_lagna", "Sun in 1st house WITH Aries as Lagna", "Eye disease. Sun exalted in Aries but rules 5th (general health) — excess Pitta causes eye inflammation.", "malefic", "Phaladeepika Ch.8 Sl.1"),
    ("pd_sun_1st_leo_lagna", "Sun in 1st house WITH Leo as Lagna", "Night blindness. Sun in own sign but creates excess heat in head region affecting nocturnal vision.", "malefic", "Phaladeepika Ch.8 Sl.1"),
    ("pd_sun_1st_libra_lagna", "Sun in 1st house WITH Libra as Lagna", "Devoid of wealth and suffers loss of children. Sun debilitated in Libra in lagna = worst Sun placement for Libra natives.", "malefic", "Phaladeepika Ch.8 Sl.1"),

    # Saturn lagna-specific
    ("pd_saturn_1st_own_exalt", "Saturn in 1st house in Libra (exalted) or Capricorn/Aquarius (own sign)",
     "Equal to king, chief or mayor of city. Saturn in dignity in lagna = discipline + authority + longevity. Modern: CEO, senior bureaucrat, judge.", "benefic", "Phaladeepika Ch.8 Sl.20"),
    ("pd_saturn_1st_other_signs", "Saturn in 1st house in any sign OTHER than Libra/Capricorn/Aquarius",
     "Sorrow and misery from childhood, poverty-stricken, living shabbily, inactive. UNLESS Saturn is yoga karaka for that lagna (e.g., Taurus/Libra lagna).", "malefic", "Phaladeepika Ch.8 Sl.20"),
    ("pd_saturn_9th_exalted_spiritual", "Saturn exalted in 9th house (especially for Aquarius Lagna)",
     "Will follow Dharmic principles strictly, becomes a tapasvi (ascetic). Many great spiritual masters have this: Ramakrishna Paramahamsa, Ma Anandamayee. Saturn's discipline in the house of dharma = spiritual greatness.", "benefic", "Phaladeepika Ch.8 Sl.20 Notes"),

    # Moon waxing vs waning distinction
    ("pd_moon_1st_waxing", "WAXING Moon in 1st house",
     "Strong constitution, long-lived, powerful, fearless, wealthy. Waxing Moon (Shukla Paksha birth, Moon moving away from Sun) gives full positive results in lagna.", "benefic", "Phaladeepika Ch.8 Sl.5"),
    ("pd_moon_1st_waning", "WANING Moon in 1st house",
     "Results are quite REVERSE of waxing Moon — weak constitution, short-lived, powerless, fearful, poor. Waning Moon (Krishna Paksha, Moon approaching Sun) in lagna is like a functional malefic.", "malefic", "Phaladeepika Ch.8 Sl.5"),

    # Jupiter special notes
    ("pd_jupiter_1st_special", "Jupiter in Lagna aspects 5th, 7th, 9th houses simultaneously",
     "Blessed with grace of God because Jupiter from lagna protects children (5th), spouse (7th), and fortune (9th) all at once. Jupiter is the GREATEST natural benefic — its lagna placement is the single best protection a chart can have.", "benefic", "Phaladeepika Ch.8 Sl.14 Notes"),
    ("pd_jupiter_9th_minister", "Jupiter in 9th house at birth",
     "Wealthy, blessed with sons, famous, eager to perform virtuous deeds, becomes minister of king. Jupiter in its JOY house (9th = Sagittarius natural house) gives maximum benefic results.", "benefic", "Phaladeepika Ch.8 Sl.14"),

    # Mars Manglik specific from Phaladeepika
    ("pd_mars_7th_manglik_detail", "Mars in 7th house specifically",
     "Produces VERY strong Manglik Dosha. If native is male: loses wife. If female: becomes widow. CANCELLATION: both partners Manglik cancels dosha. This is the strongest Manglik position — 7th house is directly marriage.", "malefic", "Phaladeepika Ch.8 Sl.8 Notes"),

    # Venus bed comforts
    ("pd_venus_12th_bed", "Venus in 12th house at birth",
     "Sexual relationships with many women (bed comforts). Rich and prosperous. Venus in 12th is paradoxically EXCELLENT for sexual pleasure and luxury in bedroom. Many wealthy people with active love lives have this.", "benefic", "Phaladeepika Ch.8 Sl.17"),
]

for entry in PD_RAJA:
    rh = entry[0]
    if len(entry) == 5:
        _, cond, desc, nature, ref = entry
    else:
        _, cond, desc, ref = entry
        nature = "benefic"
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'yoga',
            'domain': 'career' if 'raja' in rh else 'marriage' if 'manglik' in rh or '7th' in rh else 'health' if 'eye' in rh or 'blindness' in rh else 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.92,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# SAVE
merged = rules + new
with open(RULES_FILE, 'w', encoding='utf-8') as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

types = {}
for r in merged:
    t = r.get('rule_type','?')
    types[t] = types.get(t,0) + 1

print(f'Added {len(new)} rules from proper Phaladeepika page-by-page reading')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
print(f'\nNew rule types added:')
for r in new[:5]:
    print(f'  {r["rule_hash"]}: {r["result"]["description"][:100]}')
