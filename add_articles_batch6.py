"""Batch 6: Rules from articles - read page by page"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# FOREIGN TRAVEL RULES (from article, 6 pages, fully read)
# ══════════════════════════════════════════════════════════════════

FOREIGN = [
    ("foreign_4th_lord_12th", "4th lord placed in 12th house", "Native finds more auspicious living abroad than at native place. Home (4th) moving to foreign (12th).", "mixed"),
    ("foreign_6th_lord_travel", "6th lord in travel-related yogas", "Person travels to foreign country on official assignments by employer. Service-related travel.", "mixed"),
    ("foreign_malefic_8th", "Malefic planet in 8th house", "Indicates foreign travel. 8th being watery house plays role in overseas travel.", "mixed"),
    ("foreign_dual_movable_9th", "Dual or movable sign in 9th house", "Enhances probability of foreign travels compared to fixed signs in 9th.", "benefic"),
    ("foreign_12th_lord_debilitated", "12th lord inauspicious or debilitated from ascendant", "Indicates foreign travels. 12th house = life away from home.", "mixed"),
    ("foreign_7th_lord_8_9_12", "7th lord associated with 8th, 9th, or 12th house", "Foreign travel after marriage. Spouse connected to foreign settlement.", "mixed"),
    ("foreign_lagna_rahu", "Lagna/lagna lord connected with Rahu (conjunction/aspect/exchange)", "Rahu indicates foreign country. Connection to lagna = native goes abroad.", "mixed"),
    ("foreign_4th_lord_7_9_12", "4th house/lord connected with 7th/9th/12th lord", "Home (4th) connecting to foreign houses = leaving homeland.", "mixed"),
    ("foreign_saturn_4_7_12", "Saturn in 4th, 7th, or 12th house", "Creates chance to settle down in foreign country. Saturn restricts homeland connection.", "mixed"),
    ("foreign_sun_east", "Sun involvement in foreign travel yogas", "Travel towards eastern direction. Long distance travel (Sun = large/far).", "mixed"),
    ("foreign_moon_northwest", "Moon involvement in foreign travel yogas", "Travel towards north-western direction. Frequent travels.", "mixed"),
    ("foreign_mars_south_air", "Mars involvement in foreign travel yogas", "Travel towards southern direction. Medium distance travel by air.", "mixed"),
    ("foreign_mercury_north_business", "Mercury involvement in foreign travel yogas", "Travel towards northern direction. Related to business, science, education.", "mixed"),
    ("foreign_saturn_west_long", "Saturn involvement in foreign travel yogas", "Travel towards western direction. Long-distance travels. Settlement.", "mixed"),
    ("foreign_venus_southeast", "Venus involvement in foreign travel yogas", "Travel towards south-eastern direction. Leisure and entertainment purpose.", "mixed"),
    ("foreign_rahu_secret", "Rahu involvement in foreign travel yogas", "Secret journeys, diplomatic visits. Forced to go far from birthplace.", "mixed"),
    ("foreign_timing_dasha", "Foreign travel timing: dasha of 7th/9th/12th lord or planets connected to these houses", "Timing: dasha of these lords, Rahu/Venus/Moon in 12th dashas, Saturn crossing natal Sun by transit, Jupiter aspecting 9th/12th by transit.", "mixed"),
    ("foreign_sade_sati_travel", "Foreign journeys during Sade Sati", "Sade Sati period (Saturn transiting 12th/1st/2nd from Moon) can trigger foreign travel as part of life upheaval.", "mixed"),
]

for rh, cond, desc, nature in FOREIGN:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'travel',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Foreign Travel article (astropdfdb)'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# MANGLIK DOSHA CANCELLATION (from article, 3 pages, fully read)
# These are MORE SPECIFIC than what we had before
# ══════════════════════════════════════════════════════════════════

MANGLIK_CANCEL = [
    ("manglik_cancel_own_exalt", "Mars in own sign (Aries/Scorpio) or exalted (Capricorn) or in houses of friends (Sun/Jupiter/Moon signs)", "Manglik dosha completely cancelled. Mars comfortable in own/exalt/friend sign loses malefic marriage effect.", "benefic"),
    ("manglik_cancel_2nd_gemini_virgo", "Mars in 2nd house but in Gemini or Virgo sign", "Manglik dosha cancelled. Mercury's sign intellectual nature neutralizes Mars aggression in 2nd.", "benefic"),
    ("manglik_cancel_12th_taurus_libra", "Mars in 12th house but in Taurus or Libra sign", "Manglik dosha cancelled. Venus's sign softens Mars in 12th house.", "benefic"),
    ("manglik_cancel_7th_cancer_capricorn", "Mars in 7th house but in Cancer or Capricorn sign", "Manglik dosha cancelled. Cancer = debilitation (weak Mars), Capricorn = exaltation (dignified Mars) — both reduce 7th house damage.", "benefic"),
    ("manglik_cancel_8th_sagittarius_pisces", "Mars in 8th house but in Sagittarius or Pisces sign", "Manglik dosha cancelled. Jupiter's signs bring wisdom and protection to Mars in 8th.", "benefic"),
    ("manglik_cancel_cancer_leo_lagna", "For Cancer or Leo ascendant: Mars is Yoga Karaka", "Mars is the MOST BENEFICIAL planet for Cancer and Leo. It cannot cause Manglik dosha regardless of house — it's the yoga karaka!", "benefic"),
    ("manglik_cancel_aquarius_4_8", "For Aquarius ascendant: Mars in 4th or 8th house", "Manglik dosha cancelled for Aquarius lagna. Mars owns 3rd+10th — not primarily a marriage-damaging planet.", "benefic"),
    ("manglik_cancel_benefic_lagna", "Benefic Jupiter or Venus in ascendant", "Manglik dosha cancelled when Jupiter or Venus protects the lagna. Their benefic energy overrides Mars.", "benefic"),
    ("manglik_cancel_jupiter_moon_aspect", "Mars conjunct or aspected by Jupiter or Moon", "Jupiter's aspect = greatest protection. Moon's association = emotional softening. Either cancels Manglik dosha.", "benefic"),
    ("manglik_cancel_sun_mer_sat_rahu", "Mars conjunct/aspected by Sun, Mercury, Saturn, or Rahu", "Multiple planetary association dilutes Mars's singular Manglik effect. IMPORTANT: this means MOST Mars placements get cancelled!", "benefic"),
    ("manglik_no_double", "There is NO SUCH THING as 'double Manglik' dosha", "'Double Manglik' is a myth created by commercial astrologers. Classical texts mention only single Manglik dosha with numerous cancellations. The term 'double Manglik' has no classical basis.", "mixed"),
]

for rh, cond, desc, nature in MANGLIK_CANCEL:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'marriage',
            'condition': {'planets': ['Mars'], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature,
                      'common_misconception': 'Most commercial astrologers over-apply Manglik dosha without checking cancellation conditions'},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Manglik Cancellation article + BPHS + Brihat Jataka'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# GRAHA YUDDHA (Planetary War) RULES (from article, 40 pages read)
# ══════════════════════════════════════════════════════════════════

GRAHA_YUDDHA = [
    ("graha_yuddha_definition", "When two planets are within 1° of each other = Graha Yuddha (Planetary War)",
     "The planet with higher latitude WINS the war. The LOSER loses its significations during its dasa. Winner's significations are enhanced. Only applies to Mars/Mercury/Jupiter/Venus/Saturn — NOT Sun, Moon, Rahu, Ketu.", "mixed"),
    ("graha_yuddha_winner", "Planet with higher latitude or greater brightness WINS the planetary war",
     "Winner: enhanced results in its dasa. Its house lordship matters PROSPER. Loser: devastating results — loses power as house lord AND as karaka. Ascendant lord losing Graha Yuddha = severe health/personality problems.", "mixed"),
    ("graha_yuddha_friends", "Graha Yuddha between friendly planets = less severe effects",
     "When the warring planets are natural friends, the damage is reduced. The friendship mitigates the worst effects. Still not good but not devastating.", "mixed"),
    ("graha_yuddha_enemies", "Graha Yuddha between enemy planets = most severe effects",
     "Enemy planets in war = maximum damage to the loser. The winner dominates completely. This is the most destructive type of planetary war.", "malefic"),
    ("graha_yuddha_nakshatra", "The Graha Yuddha is affected by the sign lord and nakshatra lord hosting the war",
     "If the sign lord supports one of the warring planets (friendship), that planet gets advantage. The nakshatra lord also modifies — being in a benefic nakshatra helps the warrior planet.", "mixed"),
]

for rh, cond, desc, nature in GRAHA_YUDDHA:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'dignity', 'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Graha Yuddha article (40 pages) + Surya Siddhanta'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# RAJ BHANGA (Cancellation of Raja Yoga) — from article
# ══════════════════════════════════════════════════════════════════

RAJ_BHANGA_RULES = [
    ("raj_bhanga_debil_10th", "10th lord debilitated + Saturn in 10th + malefics in kendras without benefic support",
     "Raja Yoga cancelled = Raj Bhanga. Native falls from high position. The higher the rise, the harder the fall. Career destruction.", "malefic"),
    ("raj_bhanga_yoga_karaka_weak", "Yoga Karaka planet debilitated or combust or in 6/8/12",
     "Even the most powerful Yoga Karaka (Saturn for Taurus/Libra, Mars for Cancer/Leo) cannot give Raja Yoga if it is severely weakened.", "malefic"),
    ("raj_bhanga_during_dasha", "Raj Bhanga manifests during dasha of the afflicting planet, not the yoga-forming planet",
     "A person may enjoy Raja Yoga during favorable dashas but experience Raj Bhanga when the dasha of the afflicting/obstructing planet arrives.", "malefic"),
]

for rh, cond, desc, nature in RAJ_BHANGA_RULES:
    if rh not in existing:
        new.append({
            'rule_hash': rh, 'rule_type': 'yoga', 'domain': 'career',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Raj Bhanga article + BPHS'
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

print(f'Added {len(new)} rules from Articles (Batch 6)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nComplete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
