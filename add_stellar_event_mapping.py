"""Add stellar event-to-house mapping + remaining Nadi rules from Roots of Nadi pp.206-419"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# EVENT → HOUSE NUMBER MAPPING (Roots of Nadi p.416)
# This is critical for the prediction engine — tells which houses to check for which events
# ══════════════════════════════════════════════════════════════════

EVENT_HOUSES = [
    ("event_job", "Job/employment", [10, 2, 6, 11], "Houses 10 (career), 2 (income), 6 (service), 11 (gains) activated = employment opportunity"),
    ("event_promotion", "Promotion/career change", [10, 2, 3, 11], "Houses 10+2+3+11 = promotion with income increase and initiative leading to gains"),
    ("event_transfer", "Job transfer", [10, 3, 11, 12], "Houses 10+3 (short travel) +11 (new circle) +12 (leaving current) = work transfer"),
    ("event_suspension", "Job suspension", [10, 12, 8], "Houses 10+12 (loss of work) +8 (sudden reversal) = suspension from service"),
    ("event_job_loss", "Termination/sacked", [10, 8, 6, 12], "Houses 10+8 (destruction) +6 (service end) +12 (loss) = terminated from employment"),
    ("event_self_employment", "Self employment/business start", [7, 2, 10], "Houses 7 (business) +2 (capital) +10 (profession) = starting own business"),
    ("event_business_profit", "Business profit", [7, 2, 11], "Houses 7+2+11 = business bringing income and gains"),
    ("event_business_loss", "Business loss", [7, 6, 8, 12], "Houses 7+6+8+12 = business causing debt, sudden loss, and expenses"),
    ("event_partnership_good", "Good business partnership", [7, 5, 11], "Houses 7 (partnership) +5 (intelligence/luck) +11 (gains) = profitable partnership"),
    ("event_partnership_bad", "Bad partnership", [7, 6, 12], "Houses 7+6 (enmity) +12 (loss) = partnership causing losses"),
    ("event_interview_success", "Interview success", [3, 5, 11], "Houses 3 (communication) +5 (intelligence) +11 (fulfillment) = interview cleared"),
    ("event_interview_failure", "Interview failure", [3, 8, 12], "Houses 3+8 (obstacle) +12 (loss) = interview not cleared"),
    ("event_marriage", "Marriage event", [7, 2, 11], "Houses 7 (spouse) +2 (family addition) +11 (desire fulfillment) = marriage happening"),
    ("event_divorce", "Divorce/separation", [7, 1, 6, 10], "Houses 7+1 (self vs spouse) +6 (conflict/litigation) +10 (legal proceedings) = separation/divorce"),
    ("event_childbirth", "Child birth", [5, 2, 11], "Houses 5 (children) +2 (family growth) +11 (desire fulfilled) = child born"),
    ("event_child_loss", "Child loss/problems", [5, 8, 12], "Houses 5+8 (death/danger) +12 (loss) = problems with/loss of children"),
    ("event_education_success", "Education success", [4, 5, 9, 11], "Houses 4 (education) +5 (intellect) +9 (higher learning) +11 (achievement) = educational milestone"),
    ("event_education_break", "Education interruption", [4, 8, 12], "Houses 4+8 (break) +12 (loss) = education interrupted or discontinued"),
    ("event_foreign_travel", "Foreign travel/settlement", [9, 12, 3], "Houses 9 (long travel) +12 (foreign) +3 (movement) = going abroad"),
    ("event_property_gain", "Property purchase", [4, 2, 11], "Houses 4 (property) +2 (wealth) +11 (gain) = property acquired"),
    ("event_property_loss", "Property loss", [4, 8, 12], "Houses 4+8 (sudden) +12 (loss) = property lost or sold under pressure"),
    ("event_vehicle_gain", "Vehicle purchase", [4, 2, 11], "Houses 4 (vehicle) +2 (purchase) +11 (fulfillment) = vehicle acquired"),
    ("event_accident", "Accident/injury", [8, 6, 12], "Houses 8 (sudden event) +6 (injury) +12 (hospitalization) = accident happening"),
    ("event_surgery", "Surgery/operation", [6, 8, 12], "Houses 6 (disease) +8 (surgery/cutting) +12 (hospital) = surgical procedure"),
    ("event_hospitalization", "Hospitalization", [6, 8, 12], "Houses 6+8+12 = hospital stay. All three dusthanas activated simultaneously"),
    ("event_recovery", "Health recovery", [6, 1, 5, 11], "Houses 6 (disease) +1 (body) +5 (positivity) +11 (recovery) = health improving"),
    ("event_wealth_gain", "Sudden wealth/windfall", [2, 8, 11], "Houses 2 (wealth) +8 (sudden/unearned) +11 (gains) = unexpected money"),
    ("event_debt", "Debt/financial trouble", [6, 8, 12], "Houses 6 (debt) +8 (crisis) +12 (loss) = financial difficulties/loans"),
    ("event_legal_win", "Legal victory", [6, 1, 11], "Houses 6 (litigation) +1 (self winning) +11 (gain) = court case won"),
    ("event_legal_loss", "Legal defeat", [6, 7, 12], "Houses 6+7 (opponent wins) +12 (loss) = court case lost"),
    ("event_spiritual", "Spiritual initiation/progress", [9, 5, 12], "Houses 9 (dharma) +5 (mantra/past merit) +12 (moksha) = spiritual milestone"),
    ("event_death_relative", "Death of a relative", [2, 7, 8, 12], "Marana houses 2+7 + houses 8+12 activated for the relevant family member's significator house"),
]

for rh, name, houses, desc in EVENT_HOUSES:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'event_house_mapping',
            'domain': 'timing',
            'condition': {'planets': [], 'houses': houses, 'description': f'{name}: houses {houses} must be activated'},
            'result': {'description': desc, 'nature': 'mixed'},
            'llm_confidence': 0.88,
            'refined_text': f'{name}: houses {houses}',
            'classical_reference': 'Roots of Nadi Astrology p.416 (Stellar event-house mapping)'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# NADI LOVE/MARRIAGE COMBINATION RULES (from Roots of Nadi p.207)
# ══════════════════════════════════════════════════════════════════

NADI_LOVE = [
    ("nadi_ven_rahu_mars_separation", "Venus+Rahu+Mars in same sign or same direction in MALE chart", "Separation in marriage. Venus (wife) afflicted by Rahu (unconventional) + Mars (aggression) = wife separates.", "malefic"),
    ("nadi_ven_rahu_mars_female", "Venus+Rahu+Mars in same sign or same direction in FEMALE chart", "Ill treatment to husband by wife. In female chart this combination makes the native aggressive toward spouse.", "malefic"),
    ("nadi_mercury_ketu_love", "Mercury+Ketu in same sign or same direction, especially in human/odd signs", "Love affair indicated. If supported by Jupiter or Venus = turns into marriage. Mars breaks the love affair. Moon association brings blame. Saturn involvement = love at workplace. Sun = fair and known affair, succeeds only with Jupiter aspect.", "mixed"),
    ("nadi_venus_moon_mars_ketu", "Venus+Moon while Mars crosses Ketu", "Pregnancy before marriage. Venus (relationship) + Moon (fertility) activated while Mars transits Ketu = conception before formal marriage.", "mixed"),
]

for rh, cond, desc, nature in NADI_LOVE:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'nadi',
            'domain': 'marriage',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Roots of Nadi Astrology p.207'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# NADI TRANSIT RULES — Planet-on-Planet transit effects (pp.220-221)
# ══════════════════════════════════════════════════════════════════

NADI_TRANSIT = [
    ("nadi_transit_mer_on_sat", "Transit Mercury on natal Saturn", "Business gains, land gains, help from friends. Mercury (business) activating Saturn (profession) = commercial success.", "benefic"),
    ("nadi_transit_sat_on_ven", "Transit Saturn on natal Venus", "Marriage prospects, affluence, assets, celebrations, financial fortune. BUT wife may suffer health/laziness. Saturn (commitment) on Venus (marriage) = marriage solidifying.", "mixed"),
    ("nadi_transit_ven_on_sat", "Transit Venus on natal Saturn", "Wife/female at home feels lazy, health problems. BUT unexpected celebrations, financial fortune. Venus temporarily softening Saturn's hardness.", "mixed"),
    ("nadi_transit_sat_on_sat", "Transit Saturn on natal Saturn (Saturn Return)", "Saturn itself is work-indicating planet. Transit over natal = maximum career pressure and restructuring. First return ~29 years = adult responsibility begins. Second return ~58 = retirement/legacy phase.", "mixed"),
]

for rh, cond, desc, nature in NADI_TRANSIT:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'transit',
            'domain': 'timing',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Roots of Nadi Astrology pp.220-221'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# NAKSHATRA STAR LORD EXCHANGE EFFECTS (pp.296-321)
# When planets are in each other's nakshatras
# ══════════════════════════════════════════════════════════════════

STAR_EXCHANGE = [
    ("star_rahu_in_mercury", "Rahu in nakshatra of Mercury", "Recovery of lost asset, limited commercial progress, improvement in learning, dissatisfaction. Sibling overcomes danger, change in education course.", "mixed"),
    ("star_mercury_in_ketu", "Mercury in nakshatra of Ketu", "Low income, loss in trade, sudden undesirable events, education problems. EXCEPT: education in medicine/law/spiritual matters succeeds.", "mixed"),
    ("star_ketu_in_mercury", "Ketu in nakshatra of Mercury", "Native may become reluctant with slow progress, meager gains. Hint of spiritual intelligence developing.", "mixed"),
]

for rh, cond, desc, nature in STAR_EXCHANGE:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'nakshatra',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.82,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Roots of Nadi Astrology pp.296-321'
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

print(f'Added {len(new)} rules (Event-house mapping + Nadi love/transit + Star exchange)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nComplete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
