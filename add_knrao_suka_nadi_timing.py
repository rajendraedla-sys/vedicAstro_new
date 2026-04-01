"""Add rules from KN Rao, Suka Nadi, and Timing books - read page by page"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# KN RAO METHODOLOGY RULES (from Learn Predictive Techniques, pp.10-155)
# ══════════════════════════════════════════════════════════════════

KNRAO = [
    # === SATURN-VENUS INTERACTION (KN Rao's primary research) ===
    ("knr_saturn_venus_dasha", "Saturn dasha with Venus antardasha or Venus dasha with Saturn antardasha",
     "This is KN Rao's KEY research: Saturn-Venus period brings major life events — marriage, career peak or fall, property, luxury or austerity. The POSITIONAL relationship between Saturn and Venus in the birth chart determines whether results are positive or negative. If Saturn-Venus are in kendra/trikona from each other = positive. In 6-8 or 2-12 = challenging.", "mixed", "KN Rao: Learn Predictive Techniques Ch.5"),

    ("knr_saturn_venus_marriage", "Saturn-Venus period often triggers marriage, especially if Venus is 7th lord or connected to 7th",
     "KN Rao demonstrated through hundreds of charts that Saturn-Venus dasha combinations are the most common marriage triggers. Saturn delays but Venus activates relationships. The transit of Saturn over natal Venus or 7th cusp during this dasha = marriage timing.", "mixed", "KN Rao: Saturn-Venus research"),

    ("knr_saturn_venus_death", "Saturn-Venus period can inflict death if both are marakas (lords of 2nd/7th) and severely afflicted",
     "Venus-Mercury-Saturn or Saturn-Venus-Mars sub-periods can cause death when both Saturn and Venus own maraka houses AND are connected to 8th house. This is KN Rao's finding about when Saturn-Venus turns lethal.", "malefic", "KN Rao Ch.5 case studies"),

    # === PAC-DARES METHOD ===
    ("knr_pac_dares", "PAC-DARES: Position, Aspect, Conjunction — Dasha, Antardasha, Return, Entry, Sade Sati",
     "KN Rao's fundamental methodology: (1) Analyze Position of planets in houses/signs, (2) Aspects received and given, (3) Conjunctions. Then for timing: (4) Current Dasha period, (5) Antardasha, (6) Saturn Return (~29 years), (7) Jupiter Entry into key signs, (8) Sade Sati phases. ALL must converge for an event to happen.", "mixed", "KN Rao: PAC DARES methodology"),

    # === DOUBLE TRANSIT THEORY (KN Rao's timing breakthrough) ===
    ("knr_double_transit", "For any major event, BOTH Jupiter and Saturn must transit key houses simultaneously (Double Transit Theory)",
     "KN Rao's most important timing rule: Marriage happens when BOTH Jupiter AND Saturn aspect/occupy the 7th house, 7th lord, or Venus by transit simultaneously. Career change when both transit 10th house matters. No event happens without DOUBLE TRANSIT agreement. This is the single most reliable timing technique in modern Vedic astrology.",
     "mixed", "KN Rao: Double Transit Theory"),

    ("knr_double_transit_marriage", "Marriage timing: Jupiter and Saturn both transiting over/aspecting 7th house, 7th lord, or Venus simultaneously",
     "Identify the Dasha that promises marriage (7th lord dasha, Venus dasha, etc.). Then find the year when Jupiter AND Saturn both influence 7th house matters by transit. That specific window = marriage month. Cross-verify with Narayana Dasha (Jaimini) for confirmation.", "mixed", "KN Rao: Timing of Marriage"),

    ("knr_double_transit_career", "Career change: Jupiter and Saturn both transiting over/aspecting 10th house, 10th lord, or Sun simultaneously",
     "Career milestones (promotion, job change, business start) happen when both Jupiter and Saturn activate 10th house matters by transit during appropriate Dasha. Jupiter gives opportunity, Saturn gives responsibility/authority.", "mixed", "KN Rao: Double Transit for Career"),

    # === NAVAMSA IMPORTANCE (KN Rao emphasis) ===
    ("knr_navamsa_primary", "Navamsa (D9) chart is as important as Rasi chart for predictions; some say MORE important for marriage",
     "KN Rao emphasizes: Do NOT predict marriage from Rasi alone. D9 must confirm. A badly placed 7th lord in Rasi but well-placed in D9 = marriage happens eventually. Well-placed in Rasi but badly placed in D9 = marriage exists on paper but is unhappy. The D9 lagna lord's strength determines overall life quality after marriage.", "mixed", "KN Rao methodology"),

    ("knr_vargottama_power", "Planet in same sign in both Rasi and Navamsa (Vargottama) has exceptional strength",
     "Vargottama planets give 100% of their promise. Even a debilitated planet that is Vargottama gains significant strength. Vargottama Lagna is the strongest possible Lagna.", "benefic", "KN Rao + classical texts"),

    # === DASHAMSA FOR CAREER (KN Rao) ===
    ("knr_dashamsa_career", "Career must be judged from D10 (Dashamsa) chart, not just Rasi 10th house",
     "D10 lagna determines career nature. D10 10th house determines career success/authority. D10 7th house = business partnerships. D10 2nd = income from career. Planets in D10 kendras = career pillars. KN Rao: 'I never predict career without D10.'", "mixed", "KN Rao: Dashamsa methodology"),

    # === CHARA DASHA MARRIAGE TIMING (KN Rao) ===
    ("knr_chara_dasha_marriage_timing", "In Chara Dasha: marriage happens when dasha sign or antardasha sign activates 7th from Upapada, Venus, or Darakaraka",
     "KN Rao's Chara Dasha marriage timing: (1) Find Upapada Lagna (UL), (2) Find Darakaraka (DK), (3) Marriage occurs when Chara Dasha sign is 7th from UL, or contains DK, or aspects Venus. Cross-check with Double Transit.", "mixed", "KN Rao: Chara Dasha timing"),

    # === TRANSIT OF SATURN MARRIAGE RULE ===
    ("knr_saturn_transit_darakaraka", "When Saturn in transit reaches the sign containing Darakaraka or aspects it = marriage year (if dasha supports)",
     "KN Rao demonstrated with Indira Gandhi, Rajiv Gandhi, Sanjay Gandhi charts: Saturn's transit over natal Darakaraka or DK's 7th is a reliable marriage timing indicator. Combined with Jupiter transit and appropriate dasha = exact timing.", "mixed", "KN Rao case studies (pp.91-97)"),
]

for rh, cond, desc, nature, ref in KNRAO:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'timing',
            'domain': 'timing',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.92,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# SUKA NADI LAGNA-SPECIFIC RULES (from reading pp.5-40)
# ══════════════════════════════════════════════════════════════════

SUKA = [
    ("suka_gemini_saturn_moon", "For Gemini native: even if Saturn afflicts Moon, it won't cause severe damage",
     "Saturn owns 8th+9th for Gemini. 9th lordship protects Moon from Saturn's malefic effects. Lagna-specific exemption rule.", "mixed", "Suka Nadi Doctrine"),
    ("suka_taurus_moon_mars_7th", "For Taurus: Moon and Mars together in 7th gives wealth despite Moon's debilitation fall",
     "Chandra-Mangala Yoga in 7th for Taurus: even though Moon falls in Scorpio (7th for Taurus), the conjunction with Mars (7th lord + yoga karaka!) overrides debilitation through ownership strength.", "benefic", "Suka Nadi"),
    ("suka_cancer_venus_exalted_saturn", "For Cancer: Venus exalted + aspected by strong Saturn = great fortune",
     "Venus exalted in Pisces (9th for Cancer) aspected by Saturn = fortune through discipline + luxury combination. Cancer lagna benefits enormously from strong 9th house Venus.", "benefic", "Suka Nadi"),
    ("suka_jupiter_2nd_wealth_children", "Jupiter in 2nd house bestows wealth AND ensures wealth for children too",
     "Jupiter in 2nd is not just personal wealth — it ensures generational wealth transfer. Children inherit both material and intellectual wealth.", "benefic", "Suka Nadi"),
    ("suka_venus_lords_wealth", "Venus joining lords of 1st+2nd+11th = massive wealth influx",
     "Triple combination of self (1st), wealth (2nd), and gains (11th) lords with Venus (luxury karaka) = extraordinary financial accumulation.", "benefic", "Suka Nadi"),
    ("suka_moon_mercury_2nd_wealth", "Moon+Mercury in 2nd with Jupiter aspect = wealth galore",
     "Moon (public) + Mercury (business) in 2nd (wealth) aspected by Jupiter (expansion) = wealth through public-facing business. Banking, trading, food industry.", "benefic", "Suka Nadi"),
    ("suka_saturn_libra_capricorn_wealth", "Saturn in Libra or Capricorn with position/riches aspect = authority and wealth",
     "Saturn in exaltation (Libra) or own sign (Capricorn) aspected by wealth-giving planets = great authority and lasting wealth. Saturn's discipline + dignity = empire builder.", "benefic", "Suka Nadi"),
    ("suka_mars_9th_venus_aspect", "Mars in 9th aspected by Venus = abundant wealth",
     "Mars (property/action) in 9th (fortune) + Venus aspect (luxury) = fortune through real estate, construction, or military-luxury intersection.", "benefic", "Suka Nadi"),
    ("suka_moon_2nd_waxing_speech", "Waxing Moon in 2nd counters speech defects; waning Moon confirms them",
     "Critical distinction: waxing Moon in 2nd = sweet eloquent speech, wealth through communication. Waning Moon in 2nd = stammering, financial struggles, family discord.", "mixed", "Suka Nadi"),
    ("suka_sun_strong_father", "If Sun is strong = long-living father. Sun weak = father troubles.",
     "Sun's strength is the PRIMARY indicator for father's longevity and wellbeing. Exalted/own sign Sun = father lives long and prospers. Debilitated/combust = father suffers.", "mixed", "Suka Nadi"),
    ("suka_cancer_saturn_mars_sun_2nd_blind", "For Cancer native: Saturn+Mars+Sun in 2nd without Jupiter aspect = blindness",
     "Triple malefic in 2nd (eye house) for Cancer = severe eye affliction. Jupiter's aspect is the ONLY salvation. Highly specific lagna+house+planet combination.", "malefic", "Suka Nadi sl.75"),
]

for rh, cond, desc, nature, ref in SUKA:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'nadi',
            'domain': 'wealth' if 'wealth' in rh else 'health' if 'blind' in rh or 'speech' in rh else 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# TIMING OF EVENTS CORE RULES (from Timing books reading)
# ══════════════════════════════════════════════════════════════════

TIMING = [
    ("timing_dasha_transit_agreement", "Events happen ONLY when both Dasha and Transit agree on the same house/planet matters",
     "Fundamental timing principle: Dasha shows WHAT is promised. Transit shows WHEN it manifests. Both must point to the same life area simultaneously. Without dasha support, even the best transit gives only mild results.", "mixed", "Timing of Events, Crux of Vedic Astrology"),

    ("timing_pratyantardasha_trigger", "Pratyantardasha (sub-sub-period) is the actual TRIGGER for events; Mahadasha sets theme, Antardasha specifies",
     "PVR Narasimha Rao: 'Pratyantardasha has to be a PERFECT indicator of any event.' MD sets the broad life theme, AD narrows to specific area, PAD triggers the exact event. For marriage: MD must connect to 7th, AD must be Venus/7th lord, PAD triggers the wedding month.", "mixed", "PVR + Timing of Events"),

    ("timing_saturn_transit_7_5_year", "Saturn takes ~7.5 years to transit through 3 signs; its transit effects are felt most when aspecting natal Moon",
     "Sade Sati: Saturn in 12th, 1st, 2nd from natal Moon. Each phase = ~2.5 years. Also: Saturn transit through natal 4th = stress at home. 7th = relationship testing. 10th = career restructuring. Saturn's transit is the SLOWEST and most impactful.", "mixed", "Timing of Events"),

    ("timing_jupiter_transit_annual", "Jupiter changes sign every ~13 months; its transit over natal planets activates their results",
     "Jupiter transit over natal Sun = career opportunity. Over Moon = emotional growth/property. Over Venus = marriage/relationship event. Over Saturn = wisdom through discipline. Jupiter is the 'enabler' — it allows things to happen that dasha promises.", "benefic", "Timing of Events"),

    ("timing_3_level_confirmation", "For ANY significant event, ALL 3 levels must agree: (1) Natal promise, (2) Dasha activation, (3) Transit trigger",
     "Level 1: Does the birth chart PROMISE this event? (e.g., is 7th house strong for marriage?) Level 2: Is the current dasha ACTIVATING this house/planet? Level 3: Are transits TRIGGERING this specific timing? All 3 must say YES for the event to happen. This is the most reliable prediction methodology.", "mixed", "Composite timing methodology"),
]

for rh, cond, desc, nature, ref in TIMING:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'timing',
            'domain': 'timing',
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

print(f'Added {len(new)} rules (KN Rao + Suka Nadi + Timing)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nBreakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
