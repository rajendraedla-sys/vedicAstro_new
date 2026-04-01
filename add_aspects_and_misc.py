"""Add aspect rules + miscellaneous rules from Phaladeepika/BPHS/Jataka Parijata reading"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# ASPECT RULES (BPHS Ch.8 + Phaladeepika)
# ══════════════════════════════════════════════════════════════════

ASPECTS = [
    # === GENERAL ASPECT RULE ===
    ("aspect_all_7th", "All planets aspect the 7th house from their position with full (100%) strength", "The 7th aspect is universal. It creates a direct energy link between the planet and the house/planet it aspects. Marriage, partnerships, and opposition energy.", "mixed", "BPHS Ch.8"),

    # === MARS SPECIAL ASPECTS ===
    ("aspect_mars_4th", "Mars has special 4th house aspect (75% strength) in addition to 7th", "Mars' 4th aspect brings energy, conflict, or courage to the house aspected. Can damage domestic peace when aspecting 4th house matters.", "mixed", "BPHS Ch.8"),
    ("aspect_mars_8th", "Mars has special 8th house aspect (100% strength) in addition to 7th", "Mars' 8th aspect brings transformative, surgical, or destructive energy. Aspect on 8th house matters creates sudden events, accidents, inheritance.", "malefic", "BPHS Ch.8"),

    # === JUPITER SPECIAL ASPECTS ===
    ("aspect_jupiter_5th", "Jupiter has special 5th house aspect (75% strength) in addition to 7th", "Jupiter's 5th aspect bestows wisdom, children blessings, and intelligence on the house aspected. Most benevolent special aspect.", "benefic", "BPHS Ch.8"),
    ("aspect_jupiter_9th", "Jupiter has special 9th house aspect (100% strength) in addition to 7th", "Jupiter's 9th aspect brings fortune, dharma, and protection. The most auspicious aspect in astrology. Protects whatever it touches.", "benefic", "BPHS Ch.8"),

    # === SATURN SPECIAL ASPECTS ===
    ("aspect_saturn_3rd", "Saturn has special 3rd house aspect (75% strength) in addition to 7th", "Saturn's 3rd aspect brings discipline, restriction, or delays to the house aspected. Can suppress courage or limit siblings.", "malefic", "BPHS Ch.8"),
    ("aspect_saturn_10th", "Saturn has special 10th house aspect (100% strength) in addition to 7th", "Saturn's 10th aspect brings responsibility, hard work, or obstruction to career/authority. Can delay but eventually solidify.", "mixed", "BPHS Ch.8"),

    # === RASI (SIGN) ASPECTS (Jaimini system) ===
    ("aspect_rasi_movable", "Movable signs (Aries, Cancer, Libra, Capricorn) aspect fixed signs except the adjacent one", "Aries aspects Leo, Scorpio, Aquarius. Cancer aspects Scorpio, Aquarius, Taurus. Used in Jaimini system.", "mixed", "BPHS Ch.8, Jaimini"),
    ("aspect_rasi_fixed", "Fixed signs (Taurus, Leo, Scorpio, Aquarius) aspect movable signs except the adjacent one", "Taurus aspects Cancer, Libra, Capricorn. Used in Jaimini Chara dasha predictions.", "mixed", "BPHS Ch.8, Jaimini"),
    ("aspect_rasi_dual", "Dual signs (Gemini, Virgo, Sagittarius, Pisces) aspect the other three dual signs", "Gemini aspects Virgo, Sagittarius, Pisces. Important in Jaimini rasi dasha predictions.", "mixed", "BPHS Ch.8, Jaimini"),

    # === ASPECT EFFECT RULES ===
    ("aspect_benefic_lagna", "Benefic aspects on Lagna give good health, fame, and personality", "Jupiter/Venus/strong Moon/unafflicted Mercury aspecting Lagna protects health and enhances personality.", "benefic", "Phaladeepika"),
    ("aspect_malefic_7th", "Malefic aspects on 7th house cause marriage difficulties", "Mars/Saturn/Rahu aspecting 7th house delays marriage, creates discord, or causes spouse's health issues.", "malefic", "Phaladeepika"),
    ("aspect_jupiter_any_house", "Jupiter's aspect on any house protects and enhances that house's significations", "Jupiter's aspect is considered the greatest protection. Even a single aspect of Jupiter can neutralize many malefic combinations.", "benefic", "BPHS, Phaladeepika"),
    ("aspect_saturn_any_house", "Saturn's aspect causes delays, restrictions, and chronic issues for that house", "Saturn's aspect brings slow, persistent pressure. Delays rather than denies. Results come late but can be lasting.", "malefic", "BPHS, Phaladeepika"),
]

for rh, cond, desc, nature, ref in ASPECTS:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'aspect', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.92,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# COMBUSTION RULES (from Phaladeepika + BPHS)
# ══════════════════════════════════════════════════════════════════

COMBUSTION = [
    ("combust_moon", "Moon within 12° of Sun is combust (weak)", "Mental stress, mother's health issues, emotional instability. New Moon is most combust. Effects strongest in Moon dasha.", "malefic", "BPHS"),
    ("combust_mars", "Mars within 17° of Sun is combust", "Courage reduced, brothers suffer, property losses, accidents possible. Mars loses warrior energy.", "malefic", "BPHS"),
    ("combust_mercury", "Mercury within 14° of Sun is combust (12° if retrograde)", "Intelligence affected, communication problems, business losses, education delayed. Very common — Mercury often near Sun.", "malefic", "BPHS"),
    ("combust_jupiter", "Jupiter within 11° of Sun is combust", "Guru/teacher issues, children problems, fortune diminished, wisdom clouded. Serious affliction.", "malefic", "BPHS"),
    ("combust_venus", "Venus within 10° of Sun is combust (8° if retrograde)", "Marriage delayed/troubled, luxury reduced, artistic talent suppressed, spouse health issues.", "malefic", "BPHS"),
    ("combust_saturn", "Saturn within 15° of Sun is combust", "Career obstacles, chronic health, discipline tested, father-son conflict intensified.", "malefic", "BPHS"),
]

for rh, cond, desc, nature, ref in COMBUSTION:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'dignity', 'domain': 'health',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# RETROGRADE RULES (from Phaladeepika + Saravali)
# ══════════════════════════════════════════════════════════════════

RETROGRADE = [
    ("retrograde_general", "A retrograde planet gives stronger results than direct — both good and bad are amplified", "Retrograde planets are closer to Earth, hence stronger. Exalted+retrograde = may act debilitated. Debilitated+retrograde = may give exalted results (disputed).", "mixed", "Phaladeepika, Saravali"),
    ("retrograde_jupiter", "Retrograde Jupiter delays but eventually gives wisdom and wealth", "Marriage delayed, children delayed, but when results come they are substantial. Spiritual growth through delays.", "mixed", "Classical texts"),
    ("retrograde_saturn", "Retrograde Saturn intensifies karma — both restrictions and eventual rewards", "More intense discipline required. Career success comes later but lasts longer. Past-life karma accelerated.", "mixed", "Classical texts"),
    ("retrograde_venus", "Retrograde Venus creates relationship complications but deeper love eventually", "Past relationships return. Marriage timing disrupted. Unconventional love. Artistic talent may be unconventional.", "mixed", "Classical texts"),
    ("retrograde_mars", "Retrograde Mars internalizes anger — passive-aggressive or suppressed energy", "Energy directed inward. Physical ailments from suppressed anger. Property matters delayed then sudden.", "mixed", "Classical texts"),
    ("retrograde_mercury", "Retrograde Mercury disrupts communication but gives deeper analytical ability", "Contracts delayed, travel disrupted, technology issues. But excellent for research, revision, and introspection.", "mixed", "Classical texts"),
]

for rh, cond, desc, nature, ref in RETROGRADE:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'dignity', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# HOUSE SIGNIFICATION RULES (from Phaladeepika Ch.2 + Uttara Kalamrita)
# ══════════════════════════════════════════════════════════════════

HOUSE_SIGS = [
    ("house_sig_1", 1, "Body, appearance, character, health, longevity, fame, self, head, brain, general wellbeing, personality, temperament", "BPHS + Phaladeepika"),
    ("house_sig_2", 2, "Wealth, family, speech, right eye, food/diet, face, oral cavity, precious metals/gems, death (maraka), early education, values", "BPHS + Phaladeepika"),
    ("house_sig_3", 3, "Younger siblings, courage, communication, short travel, right ear, arms/hands, writing, music, neighbours, efforts, initiative", "BPHS + Phaladeepika"),
    ("house_sig_4", 4, "Mother, domestic happiness, vehicles/conveyances, landed property, education, chest/heart, fixed assets, homeland, mental peace", "BPHS + Phaladeepika"),
    ("house_sig_5", 5, "Children, intelligence, creativity, mantras/sacred knowledge, past-life merit (poorva punya), stomach, speculation/investments, romance, ministers", "BPHS + Phaladeepika"),
    ("house_sig_6", 6, "Enemies, diseases, debts, maternal uncle, service/employment, obstacles, litigation, wounds, pets, competition, daily routine", "BPHS + Phaladeepika"),
    ("house_sig_7", 7, "Marriage/spouse, partnerships, business associates, travel, sexual union, trade, death (maraka), open enemies, lower abdomen, foreign residence", "BPHS + Phaladeepika"),
    ("house_sig_8", 8, "Longevity, death, chronic diseases, transformation, occult/mysticism, inheritance, insurance, sudden events, private parts, in-laws, research", "BPHS + Phaladeepika"),
    ("house_sig_9", 9, "Fortune, father, dharma/religion, guru/teacher, long travel, higher education, pilgrimage, law, philosophy, thighs, past-life karma", "BPHS + Phaladeepika"),
    ("house_sig_10", 10, "Career/profession, karma, authority/government, fame, public life, father's welfare, knees, trade, honour, livelihood, status", "BPHS + Phaladeepika"),
    ("house_sig_11", 11, "Gains, income, elder siblings, fulfillment of desires, friends, social network, left ear, ankles, recovery from illness, ambitions", "BPHS + Phaladeepika"),
    ("house_sig_12", 12, "Losses, expenses, foreign lands, liberation (moksha), bed pleasures, sleep, hospitalization, imprisonment, feet, left eye, isolation, charity, final emancipation", "BPHS + Phaladeepika"),
]

for rh_base, house, desc, ref in HOUSE_SIGS:
    rh = f'house_sig_{house}'
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'house_signification', 'domain': 'general',
            'condition': {'planets': [], 'houses': [house], 'description': f'Significations of the {house}th house'},
            'result': {'description': desc, 'nature': 'mixed'},
            'llm_confidence': 0.95,
            'refined_text': f'House {house}: {desc[:80]}',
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

print(f'Added {len(new)} rules (aspects + combustion + retrograde + house sigs)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
