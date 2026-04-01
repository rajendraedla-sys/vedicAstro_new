"""Add functional benefic/malefic per lagna + additional rules from BPHS reading"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════
# FUNCTIONAL BENEFICS/MALEFICS PER LAGNA (BPHS Ch.34)
# Read from Santhanam Vol 1 pages 348-356
# ══════════════════════════════════════════════════════
LAGNA_RULES = [
    ("lagna_aries", "Aries",
     "Benefics: Jupiter (9th+12th, but 9th trinal lord), Sun (5th lord). Malefics: Mercury (3rd+6th), Saturn (10th+11th). Yoga Karaka: Sun (5th lord). Mars is neutral as lagna lord. Venus (2nd+7th) is a maraka (killer). Saturn despite 10th lordship is malefic due to 11th. Jupiter-Sun conjunction gives Raja Yoga.",
     "benefic_planets: Sun, Jupiter. malefic_planets: Mercury, Saturn. yoga_karaka: Sun. maraka: Venus"),

    ("lagna_taurus", "Taurus",
     "Benefics: Saturn (9th+10th — YOGA KARAKA, most powerful benefic), Mercury (2nd+5th), Sun (4th lord). Malefics: Jupiter (8th+11th), Moon (3rd lord), Venus is neutral as lagna+6th lord. Mars (7th+12th) is maraka. Saturn's dasha is the best period for Taurus natives.",
     "benefic_planets: Saturn, Mercury, Sun. malefic_planets: Jupiter, Moon. yoga_karaka: Saturn. maraka: Mars"),

    ("lagna_gemini", "Gemini",
     "Benefics: Venus (5th+12th, 5th predominates). Malefics: Mars (6th+11th), Sun (3rd lord). Saturn (8th+9th) is mixed but 9th trinal benefits outweigh. Jupiter (7th+10th) gives mixed results — kendra lord. Mercury-Venus conjunction gives yoga.",
     "benefic_planets: Venus. malefic_planets: Mars, Sun. yoga_karaka: None specific. maraka: Mars, Jupiter"),

    ("lagna_cancer", "Cancer",
     "Benefics: Mars (5th+10th — YOGA KARAKA, most powerful), Jupiter (6th+9th, 9th predominates), Moon (lagna lord). Malefics: Venus (4th+11th), Mercury (3rd+12th), Saturn (7th+8th). Mars is the single best planet — its dasha gives Raja Yoga. Sun as 2nd lord is maraka.",
     "benefic_planets: Mars, Jupiter, Moon. malefic_planets: Venus, Mercury, Saturn. yoga_karaka: Mars. maraka: Sun"),

    ("lagna_leo", "Leo",
     "Benefics: Mars (4th+9th — YOGA KARAKA), Jupiter (5th+8th, 5th predominates), Sun (lagna lord). Malefics: Mercury (2nd+11th), Venus (3rd+10th). Saturn (6th+7th) is dire malefic. Moon (12th lord) is adverse. Mars-Jupiter conjunction is extremely auspicious.",
     "benefic_planets: Mars, Jupiter, Sun. malefic_planets: Mercury, Venus, Saturn. yoga_karaka: Mars. maraka: Saturn, Mercury"),

    ("lagna_virgo", "Virgo",
     "Benefics: Mercury (1st+10th), Venus (2nd+9th). Malefics: Mars (3rd+8th), Jupiter (4th+7th), Moon (11th lord). Venus-Mercury conjunction produces yoga. Venus is also a maraka (2nd lord). Sun's role depends on association.",
     "benefic_planets: Mercury, Venus. malefic_planets: Mars, Jupiter, Moon. yoga_karaka: None specific. maraka: Venus"),

    ("lagna_libra", "Libra",
     "Benefics: Saturn (4th+5th — YOGA KARAKA), Mercury (9th+12th, 9th predominates). Malefics: Jupiter (3rd+6th, dire malefic), Sun (11th lord), Mars (2nd+7th, maraka). Moon (10th lord) is auspicious. Moon-Mercury conjunction gives Raja Yoga.",
     "benefic_planets: Saturn, Mercury, Moon. malefic_planets: Jupiter, Sun, Mars. yoga_karaka: Saturn. maraka: Mars"),

    ("lagna_scorpio", "Scorpio",
     "Benefics: Jupiter (2nd+5th), Moon (9th lord), Sun (10th lord — YOGA KARAKA with Moon). Malefics: Venus (7th+12th), Mercury (8th+11th), Saturn (3rd+4th). Mars is neutral as lagna lord. Sun-Moon conjunction gives exceptional Raja Yoga.",
     "benefic_planets: Jupiter, Moon, Sun. malefic_planets: Venus, Mercury, Saturn. yoga_karaka: Sun, Moon. maraka: Venus"),

    ("lagna_sagittarius", "Sagittarius",
     "Benefics: Mars (5th+12th, 5th predominates), Sun (9th lord). Malefics: Venus (6th+11th, only true malefic). Saturn (2nd+3rd) is maraka/killer. Mercury (7th+10th) gives yoga with Sun. Jupiter is neutral as lagna lord.",
     "benefic_planets: Mars, Sun. malefic_planets: Venus. yoga_karaka: None specific. maraka: Saturn"),

    ("lagna_capricorn", "Capricorn",
     "Benefics: Venus (5th+10th — YOGA KARAKA), Mercury (6th+9th, 9th predominates). Malefics: Mars (4th+11th), Jupiter (3rd+12th), Moon (7th lord — maraka). Saturn is neutral as lagna lord. Sun (8th lord) is adverse. Venus-Mercury conjunction gives Superior Yoga.",
     "benefic_planets: Venus, Mercury. malefic_planets: Mars, Jupiter, Moon. yoga_karaka: Venus. maraka: Moon"),

    ("lagna_aquarius", "Aquarius",
     "Benefics: Venus (4th+9th — YOGA KARAKA, only Raja Yoga planet), Saturn (1st+12th). Malefics: Jupiter (2nd+11th, dire malefic), Moon (6th lord), Mars (3rd+10th). Mercury gives middling results. Sun-Mars-Jupiter are killers.",
     "benefic_planets: Venus, Saturn. malefic_planets: Jupiter, Moon, Mars. yoga_karaka: Venus. maraka: Jupiter, Sun, Mars"),

    ("lagna_pisces", "Pisces",
     "Benefics: Mars (2nd+9th, exempt from killing despite 2nd lordship), Moon (5th lord). Malefics: Saturn (11th+12th, dire malefic), Venus (3rd+8th), Sun (6th lord), Mercury (4th+7th, killer). Mars-Jupiter conjunction gives yoga.",
     "benefic_planets: Mars, Moon. malefic_planets: Saturn, Venus, Sun, Mercury. yoga_karaka: None specific. maraka: Mercury"),
]

for rh, lagna, desc, planets_info in LAGNA_RULES:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'lagna_functional',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'lagna': lagna,
                         'description': f'Functional benefics and malefics for {lagna} Lagna'},
            'result': {'description': desc, 'nature': 'mixed', 'planets_classification': planets_info},
            'llm_confidence': 0.95,
            'refined_text': f'{lagna} Lagna: {desc[:100]}',
            'classical_reference': 'BPHS Ch.34 (Yoga Karakas), Santhanam Vol 1 pp.348-356'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════
# WEALTH YOGA RULES (BPHS Ch.41, pp.401-415)
# ══════════════════════════════════════════════════════
DHANA_YOGAS = [
    ("dhana_2_11_exchange", "2nd lord and 11th lord exchange houses", "Native will be wealthy. Also formed when they join in angle or trine.", "benefic", "BPHS Ch.41 Sl.4"),
    ("dhana_2_11_jupiter", "2nd lord conjunct Jupiter or in 2nd with Jupiter", "Native acquires wealth easily. Jupiter in 2nd as 2nd lord = abundant wealth.", "benefic", "BPHS Ch.41 Sl.3"),
    ("dhana_2_11_angular", "2nd lord in angle while 11th lord in trine, aspected by Jupiter+Venus", "Great wealth through legitimate means.", "benefic", "BPHS Ch.41 Sl.5"),
    ("dhana_poverty_6_8_12", "Lords of 2nd and 11th both in 6th/8th/12th while 2nd house has malefic", "Penury from birth, may have to beg for food.", "malefic", "BPHS Ch.41 Sl.6-7"),
    ("dhana_royal_loss", "Lords of 2nd+11th in 6/8/12, Mars in 11th, Rahu in 2nd", "Wealth lost through government penalties or fines.", "malefic", "BPHS Ch.41 Sl.8"),
    ("dhana_charitable", "Jupiter in 11th, Venus in 2nd, benefic in 12th, 2nd lord with benefic", "Expenses on religious or charitable grounds. Philanthropic wealth.", "benefic", "BPHS Ch.41 Sl.9"),
    ("dhana_fame", "2nd lord in own sign or exalted", "Native looks after his people, helps others, becomes famous.", "benefic", "BPHS Ch.41 Sl.10"),
    ("dhana_effortless", "2nd lord conjunct benefic and in Paravatamsa or higher varga dignity", "All kinds of wealth come to the family effortlessly.", "benefic", "BPHS Ch.41 Sl.11"),
    ("dhana_5_9_lords", "5th lord and 9th lord are capable of bestowing wealth", "Planets conjunct 5th or 9th lord also become wealth-givers.", "benefic", "BPHS Ch.41 Sl.16"),
    ("dhana_angular_lords", "Angular lords (1/4/7/10) in good varga dignity", "Progressive wealth: Parijata→liberal, Uttama→highly liberal, Gopura→honour, Simhasana→valorous, Poornachandra→leadership, Vaisheshika→sagely, Sridhama→ever happy.", "benefic", "BPHS Ch.41"),
    ("dhana_trikona_angle", "Lords of trines join lords of angles in kendra or trikona", "Raja Yoga producing great wealth. More powerful if both are strong.", "benefic", "BPHS Ch.41"),
    ("dhana_10_lagna_exchange", "Exchange between 10th lord and ascendant lord", "Native associated with king/authority in a great manner.", "benefic", "BPHS Ch.41 Sl.13"),
]

for rh, cond, desc, nature, ref in DHANA_YOGAS:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'wealth',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.92,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════
# MARRIAGE TIMING RULES (from BPHS Ch.19 reading, pp.163-167)
# ══════════════════════════════════════════════════════
MARRIAGE_RULES = [
    ("marriage_timing_venus_7th", "If Venus is in 7th from Moon sign, marriage at age 18", "Early marriage when Venus influences 7th from Moon.", "benefic", "BPHS Ch.19"),
    ("marriage_timing_7th_lord_navamsa", "7th lord in 7th in Navamsa, marriage at specific age based on lord", "Marriage timing derived from 7th lord's Navamsa position.", "mixed", "BPHS Ch.19"),
    ("marriage_kuja_dosha", "Mars in 1/2/4/7/8/12 from Lagna causes Kuja Dosha", "Spouse faces difficulties. Cancelled if: Mars in own/exalted sign, Jupiter aspects, both partners Manglik, Mars in specific signs. After age 28, effects reduce.", "malefic", "BPHS + multiple texts"),
    ("marriage_7th_lord_fall", "If 7th lord is in fall, native's wife destroyed (troubled)", "Severe affliction to 7th lord causes marital unhappiness.", "malefic", "BPHS Ch.19"),
    ("marriage_venus_dual_sign", "Venus in a dual sign (Gemini/Virgo/Sagittarius/Pisces)", "Native will have multiple marriages or relationships.", "mixed", "BPHS Ch.19"),
    ("marriage_worthy_spouse", "7th lord in good dignity with benefic aspect", "Native gets a worthy, beautiful, and virtuous spouse.", "benefic", "BPHS Ch.19"),
    ("marriage_7_controlled", "Planets in 5th from 7th (i.e. 11th house) denote control", "Native will be controlled by spouse if planets in 5th from 7th.", "mixed", "BPHS Ch.19"),
    ("marriage_upapada", "Upapada Lagna (UL) and its lord determine spouse quality", "UL in benefic sign with benefic aspect: beautiful, virtuous spouse. UL afflicted: troubled marriage.", "mixed", "BPHS + Jaimini"),
]

for rh, cond, desc, nature, ref in MARRIAGE_RULES:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'marriage',
            'condition': {'planets': [], 'houses': [7], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════
# LONGEVITY RULES (BPHS Ch.9 + Ch.18, pp.110-115, 167-172)
# ══════════════════════════════════════════════════════
LONGEVITY = [
    ("longevity_long", "6th lord in 6th/8th while 8th lord is in 8th, both strong with benefic aspect", "Long life (Deerghayu). Native lives 80+ years.", "benefic", "BPHS Ch.18"),
    ("longevity_medium", "Mixed placements of 6th and 8th lords in angles and trines", "Medium life (Madhyayu). Native lives 50-80 years.", "mixed", "BPHS Ch.18"),
    ("longevity_short", "8th lord in 8th conjunct malefic, no benefic aspect, Lagna lord weak", "Short life (Alpayu). If severely afflicted, death before 32.", "malefic", "BPHS Ch.18"),
    ("longevity_balarishta", "8th lord in Lagna, Moon with malefics in angles, no benefic aspect", "Child mortality (Balarishta). Death within first year if severely afflicted.", "malefic", "BPHS Ch.9"),
    ("longevity_8th_benefic", "8th house with benefic or 8th lord exalted with benefic aspect", "Longevity is enhanced. Native recovers from life-threatening situations.", "benefic", "BPHS Ch.18"),
]

for rh, cond, desc, nature, ref in LONGEVITY:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'health',
            'condition': {'planets': [], 'houses': [8], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════
# RAJA YOGA RULES (BPHS Ch.39-40, pp.388-401)
# ══════════════════════════════════════════════════════
RAJA_YOGAS = [
    ("raja_3_ascendants", "Natal Lagna, Hora Lagna, Ghatika Lagna all occupied by exalted/own-sign planets", "Extremely powerful Raja Yoga. Native becomes a ruler or equivalent.", "benefic", "BPHS Ch.39 Sl.15"),
    ("raja_moon_benefic_AL", "Moon and benefic in Arudha Lagna, Jupiter in 2nd from natal Lagna, both aspected by exalted planets", "Raja Yoga through public image and wisdom.", "benefic", "BPHS Ch.39 Sl.16"),
    ("raja_benefics_kendra_malefic_3rd", "Benefics in 1st/2nd/4th while malefic in 3rd", "Native becomes a king or equal to a king.", "benefic", "BPHS Ch.39 Sl.17"),
    ("raja_5_9_lords_strong", "5th and 9th lords in kendra/trikona, both strong and unafflicted", "Raja Yoga from trinal lords. Higher than kendra-trikona combination.", "benefic", "BPHS Ch.39"),
    ("raja_atmakaraka_5th", "Atmakaraka or Lagna lord conjunct 5th lord in angle or trine", "Native becomes a king's minister or advisor.", "benefic", "BPHS Ch.40 Sl.15"),
    ("raja_dinardha", "Birth exactly at mid-day or mid-night (within one hour)", "Native born at precise dinardha/nisardha becomes a king.", "benefic", "BPHS Ch.39"),
]

for rh, cond, desc, nature, ref in RAJA_YOGAS:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'career',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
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

print(f'Added {len(new)} new rules from BPHS reading')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
