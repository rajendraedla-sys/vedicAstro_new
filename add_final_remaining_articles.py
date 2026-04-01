"""Final remaining articles extraction"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# PRASHNA TANTRA SPECIFIC RULES (38 pages read)
# ══════════════════════════════════════════════════════════════════

PRASHNA_TANTRA = [
    ("prashna_lagna_moon_2nd_fav", "If Moon, lord of ascendant, and lord of 2nd are in favourable Muthasila in a quadrant = positive answer",
     "Prashna Tantra specific: Muthasila (applying aspect) between Lagna lord + Moon + 2nd lord in kendras = the queried matter will succeed. Financial questions answered positively.", "benefic"),
    ("prashna_bride_purity", "To check if bride is pure: examine 7th house, Venus, and Moon's condition in Prashna chart",
     "Classical Prashna rule for marriage queries: Strong 7th house + Venus unafflicted + Moon in good condition = bride is of good character. Affliction to any = concerns exist.", "mixed"),
    ("prashna_saturn_dirty_place", "In Prashna, Saturn indicates dirty/neglected place; Moon indicates watery place; Mars indicates fiery place",
     "Lost object Prashna: The planet ruling the direction or place helps locate lost items. Saturn = dirty/old location, Moon = near water, Mars = near fire/kitchen, Mercury = near books/study.", "mixed"),
    ("prashna_captivity_question", "For 'what will happen to captive' Prashna: check 12th house (imprisonment) and its lord's strength",
     "If 12th lord weak and benefics aspect = release soon. 12th lord strong with malefic = continued captivity. Modern: apply to legal cases, hospitalization, travel delays.", "mixed"),
    ("prashna_nature_of_query", "Astrologer can determine WHAT the querent wants to ask from the Prashna Lagna itself",
     "Advanced Prashna: Before the querent speaks, the astrologer examines Prashna Lagna to identify the topic. 7th house active = relationship question. 10th = career. 6th = health. This validates the astrologer's skill.", "mixed"),
]

for rh, cond, desc, nature in PRASHNA_TANTRA:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.82,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Prashna Tantra article (38p)'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# BTR CHANDRA NAVAMSA PADDATHI (23 pages read)
# ══════════════════════════════════════════════════════════════════

BTR_CHANDRA = [
    ("btr_chandra_navamsa_method", "Chandra Navamsa Paddathi: rectify birth time using Moon's navamsa position and life events",
     "Method: (1) Check Moon's navamsa sign, (2) Verify if life events match the navamsa lagna lord's dasha pattern, (3) If events don't match, adjust birth time until Moon's navamsa shifts to the correct division. Most reliable navamsa-based BTR.", "mixed"),
    ("btr_d60_most_reliable", "D60 (Shastiamsa) based event verification is the most dependable BTR method",
     "D60 changes with just 30 seconds of birth time. If a specific D60 position correctly predicts 3+ known events, the birth time is confirmed to within 30 seconds accuracy. This is the FINEST precision BTR available.", "mixed"),
    ("btr_multiple_methods", "Use MULTIPLE BTR methods simultaneously — no single method is sufficient",
     "Best practice: (1) Tattwa method for rough check, (2) Nadi pulse for refinement, (3) D60 event verification for precision, (4) KP sub-lord confirmation. Each narrows the window. Using only one = unreliable.", "mixed"),
]

for rh, cond, desc, nature in BTR_CHANDRA:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'timing', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'BTR Chandra Navamsa Paddathi article (23p)'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# JAIMINI ASTROLOGY ARTICLE ADDITIONAL RULES (13 pages read)
# ══════════════════════════════════════════════════════════════════

JAIMINI_ARTICLE = [
    ("jaimini_badhaka_chara", "For Chara (Cardinal) rasi: 8th sign from it is the Badhaka",
     "Jaimini Badhaka differs from Parashari: For Aries Lagna, 8th = Scorpio is Badhaka in Jaimini (vs 11th in Parashari). The Badhaka lord's dasha creates the maximum obstruction.", "malefic"),
    ("jaimini_argala_linchpin", "Argala is the LINCHPIN of Jaimini Astrology — more important than aspects",
     "Jaimini prediction revolves around Argala (planetary intervention). Without understanding Argala, Jaimini predictions fail. Argala from 2nd/4th/11th = support. From 3rd/10th/12th = obstruction. Primary argala overrides secondary.", "mixed"),
    ("jaimini_chara_sign_classification", "Jaimini classifies signs: Chara (Cardinal)=Aries/Cancer/Libra/Capricorn, Sthira (Fixed)=Taurus/Leo/Scorpio/Aquarius, Dwiswabhava (Dual)=Gemini/Virgo/Sagittarius/Pisces",
     "This classification determines: (1) Dasha calculation direction, (2) Badhaka placement, (3) Aspect patterns. Chara signs count forward, Sthira backward, Dual depends on odd/even.", "mixed"),
]

for rh, cond, desc, nature in JAIMINI_ARTICLE:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'jaimini', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Jaimini Astrology article (13p)'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# EXCELLENCE IN STUDIES / EDUCATION ADDITIONAL (7 pages read)
# ══════════════════════════════════════════════════════════════════

EDUCATION_EXTRA = [
    ("edu_mercury_strong_exams", "Strong Mercury (own/exalt/kendra/aspected by Jupiter) = success in competitive exams",
     "Mercury governs analytical ability needed for exams. Jupiter's aspect adds comprehensive understanding. Together = clears competitive exams. Mercury dasha with Jupiter antardasha = best exam period.", "benefic"),
    ("edu_5th_house_intelligence", "Strong 5th house + 5th lord + Mercury = exceptional intelligence and academic achievement",
     "5th house = poorva punya (past life merit) applied to intelligence. 5th lord in own/exalt + Mercury strong = genius-level intellect. Multiple planets in 5th = multi-talented.", "benefic"),
    ("edu_jupiter_guru_role", "Jupiter represents the GURU/teacher — its strength determines quality of teachers and guidance received",
     "Strong Jupiter = great teachers appear in life at the right time. Weak Jupiter = wrong guidance, fake gurus. Jupiter in 9th (natural guru house) = best placement for higher education quality.", "mixed"),
]

for rh, cond, desc, nature in EDUCATION_EXTRA:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'education',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Excellence in Studies article (7p) + classical texts'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# BHRIGU NADI JYOTISHAM MANUSCRIPT RULES (15 pages read)
# Original Bhrigu manuscript interpretation
# ══════════════════════════════════════════════════════════════════

BHRIGU_MANUSCRIPT = [
    ("bhrigu_ms_jupiter_capricorn", "In Bhrigu Nadi manuscript: Jupiter in Capricorn (debilitated) lagna with Rahu = younger siblings afflicted",
     "Original manuscript rule: Jupiter debilitated + Rahu conjunction afflicts 3rd house significations (younger siblings). The Rahu eclipses Jupiter's protection. Siblings face health/career obstacles.", "malefic"),
    ("bhrigu_ms_signification_chain", "Bhrigu Nadi reads charts by SIGNIFICATION CHAIN: planet → what it signifies → planets modifying it",
     "The Bhrigu method: (1) Identify the karaka planet for the query, (2) See what signs/planets are adjacent to it, (3) Read the CHAIN of significations forward and backward. This is different from house-based reading.", "mixed"),
]

for rh, cond, desc, nature in BHRIGU_MANUSCRIPT:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'nadi', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.82,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Bhrigu Nadi Jyotisham manuscript article (15p)'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# ADDITIONAL UNIQUE RULES FROM VARIOUS SMALL ARTICLES
# ══════════════════════════════════════════════════════════════════

MISC_SMALL = [
    # Horoscope of Saints (8 pages)
    ("saints_ketu_12th_moksha", "Ketu in 12th house + Jupiter aspect = highest moksha potential in chart",
     "From studying saint horoscopes: Ketu (liberation) in 12th (final emancipation) with Jupiter's blessing = the strongest spiritual combination. Ramana Maharshi, Yogananda, and many saints have this.", "benefic"),
    ("saints_saturn_9th_tapas", "Saturn in 9th house (especially exalted) = intense spiritual discipline (tapas)",
     "Saints with Saturn in 9th: Ramakrishna Paramahamsa (exalted Saturn in 9th). Saturn's discipline applied to dharma house = monastic dedication. Worldly matters sacrificed for spiritual progress.", "mixed"),

    # Planetary War article (4 pages) additional
    ("graha_yuddha_mars_wins", "In planetary war, Mars usually wins over Mercury and Venus due to sheer aggressive brightness",
     "Mars being closer to Earth and having ruddy brightness typically overpowers Mercury (small) and Venus (though bright, Venus avoids conflict). Mars winning = military/technical significations dominate.", "mixed"),

    # Asthamangal Prashnam (9 pages) - Kerala tradition
    ("asthamangal_method", "Asthamangal Prashnam: Kerala horary method using 8 cowrie shells/coins for instant prediction",
     "Unique Kerala method: 8 objects randomly placed represent 8 directions/houses. The arrangement reveals the answer without calculating a chart. Used for immediate Yes/No questions. Validated by centuries of Kerala tradition.", "mixed"),

    # KP System basics (5+6 pages)
    ("kp_sub_lord_decisive", "In KP System: the SUB-LORD of a house cusp is the DECISIVE factor, not the sign lord or star lord",
     "KP revolutionizes prediction: Sign lord gives general nature, Star lord narrows it, but the SUB-LORD decides YES or NO for any event. If 7th cusp sub-lord signifies 2/7/11 = marriage happens. If 1/6/10/12 = marriage denied. This binary approach gives precise results.", "mixed"),
    ("kp_ruling_planets", "KP Ruling Planets at the moment of judgment: Ascendant sign lord + star lord + Moon sign lord + star lord + day lord",
     "Ruling Planets at the moment of analysis show which planets are ACTIVE NOW. These ruling planets should match the significators of the queried event. If they do = event imminent. If not = event delayed.", "mixed"),
]

for entry in MISC_SMALL:
    if len(entry) == 4:
        rh, cond, desc, nature = entry
    else:
        rh, cond, desc = entry[:3]
        nature = "mixed"
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'yoga' if 'saint' in rh or 'moksha' in rh else 'nadi' if 'bhrigu' in rh else 'timing' if 'kp' in rh or 'prashna' in rh or 'asthamangal' in rh else 'dignity',
            'domain': 'spiritual' if 'saint' in rh or 'moksha' in rh else 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.82,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Various small articles from astropdfdb'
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

print(f'Added {len(new)} rules from final article batch')
print(f'TOTAL NOW: {len(merged)} rules')
print(f'\nFile size: ', end='')
import os
size = os.path.getsize(RULES_FILE)
print(f'{size/1024:.1f} KB')
print('\nComplete final breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
