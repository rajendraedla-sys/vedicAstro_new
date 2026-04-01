"""Rules from Timing of Events (Sanjay Rath) - read pages 1-60 + house chapters"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# TIMING OF EVENTS (Sanjay Rath) — Advanced Timing Rules
# ══════════════════════════════════════════════════════════════════

TIMING_RULES = [
    # === DASA INITIATION RULES (pp.5-13) ===
    ("timing_vimsottari_initiation", "Vimsottari dasa should be initiated from LAGNA or MOON, whichever is STRONGER",
     "Parasara/Satyacharya: Choose stronger between Lagna and Moon. If Moon is in 8th/12th from Lagna or 7th, Vimsottari from Moon will NOT yield results UNLESS Jupiter/Mercury protect. If 4+ planets in kendras from chosen point, use Tara Dasa instead.", "mixed", "Timing of Events Ch.1 pp.5-7"),

    ("timing_tara_dasa", "Tara Dasa: if 4+ planets are in kendras from Lagna/Moon, the STRONGEST planet in kendras furnishes the first dasa",
     "Tara Dasa is a variant of Vimsottari where the starting planet changes. It's named by the constellation relationship to Moon: Janma, Sampat, Vipat, Kshema, etc. Critical for charts where standard Vimsottari gives poor results.", "mixed", "Timing of Events Ch.1 p.6, BPHS 48.207-209"),

    ("timing_sudarshan_chakra", "Sudarshan Chakra progression: 1 year per house from Lagna, Sun, and Moon simultaneously",
     "Three concentric circles: Lagna (body), Sun (soul), Moon (mind). Progress at 1 year per house. The year when all three converge on a specific house = that house's matters manifest. Marriage: when all three point to 7th house matters.", "mixed", "Timing of Events Ch.1 pp.8-9"),

    ("timing_jupiter_progression", "Jupiter progresses at 1 year per sign for AUSPICIOUS events",
     "Auspicious events (marriage, children, promotion) are timed by progressing from Jupiter's sign at rate of 1 year per sign. Marriage = when progression reaches 7th from Jupiter.", "benefic", "Timing of Events Ch.1 p.9"),

    ("timing_saturn_progression", "Saturn progresses at 2.5 years per sign for INAUSPICIOUS events",
     "Inauspicious events (loss, illness, separation) are timed by progressing from Saturn's sign at 2.5 years per sign. Saturn's slow pace matches its real transit period.", "malefic", "Timing of Events Ch.1 p.9"),

    # === PREDICTIVE PRINCIPLES (pp.16-40) ===
    ("timing_saham_focus", "Sahams (Arabic Parts/Lots) FOCUS prediction on specific life events when dasa/transit are ambiguous",
     "When a planet signifies multiple events, the Saham narrows which specific event will manifest. Marriage Saham, Career Saham, etc. are calculated from specific house/planet combinations. The Saham lord's dasa = event timing.", "mixed", "Timing of Events Ch.2 pp.18-19"),

    ("timing_argala_event", "Argala (Intervention): planets in 2nd, 4th, 11th from a house SUPPORT that house's events; 3rd, 10th, 12th OBSTRUCT",
     "For any event to happen: the argala supporting the relevant house must be stronger than the obstruction. If obstruction is stronger, the event is delayed or denied. Check both natal argala and transit argala.", "mixed", "Timing of Events Ch.2 p.20"),

    ("timing_bodhak_planet", "Bodhak planet (activator): the planet that is friendly to AND aspects the dasa lord FRUCTIFIES the dasa",
     "Every dasa lord needs a 'Bodhak' (awakener) planet to trigger its results. The Bodhak must be friendly to the dasa lord AND aspect or associate with it. Without Bodhak activation, dasa results lie dormant.", "mixed", "Timing of Events Ch.2 p.28"),

    ("timing_dasa_lord_6_8_12", "Planets in 6th, 8th, 12th from dasa lord act INIMICAL during that dasa",
     "During any dasa, planets in dusthana from the dasa lord create problems. 6th = enemies/disease during that dasa. 8th = sudden obstacles. 12th = losses. This is relative to dasa lord, not lagna.", "malefic", "Timing of Events Ch.2 p.29"),

    ("timing_dasa_lord_7th_adverse", "Planets in 7th from dasa planet ALWAYS give adverse results during that dasa",
     "The 7th from dasa lord is ALWAYS problematic during the dasa period. Even benefics in 7th from dasa lord create opposition, partnership stress, or health issues during that planet's dasa.", "malefic", "Timing of Events Ch.2 p.29"),

    ("timing_badhaka_sign", "Badhaka sign: 11th from movable, 9th from fixed, 7th from dual signs — its lord causes maximum obstruction",
     "The Badhaka lord is the single most obstructive force for a lagna. During Badhaka lord's dasa: maximum delays, inexplicable obstacles, and resistance. Understanding Badhaka is essential for predicting WHY things don't happen.", "malefic", "Timing of Events Ch.2 p.29"),

    # === LONGEVITY RULES (pp.40-53) ===
    ("timing_longevity_kaksha", "Longevity is determined by Kaksha system: Lagna lord + 8th lord positions determine short/medium/long life bracket",
     "Step 1: Check Lagna lord in movable/fixed/dual sign. Step 2: Check 8th lord similarly. Step 3: Cross-reference for Alpayu (short 0-32), Madhyayu (medium 33-66), Deerghayu (long 67-100). Step 4: Refine within bracket using specific slokas.", "mixed", "Timing of Events Ch.3 pp.40-48"),

    ("timing_death_dasa", "Death occurs in the dasa of the sign in 3rd from Arudha Lagna or 3rd from sign occupied by lord of 8th from AL",
     "Jaimini death timing: the Narayana Dasa of the sign 3rd from AL or 3rd from 8th lord from AL is the death-inflicting period. For confirmation: the Shoola Dasa from the 8th house should also end.", "malefic", "Timing of Events Ch.3 p.50"),

    ("timing_death_5th_house", "Jataka Parijata: the 5th house plays crucial role in timing death — 5th is the 8th from 10th (Karma destruction)",
     "The 5th house is the MARAKA for one's Karma (8th from 10th). When 5th lord's dasa combines with transit affliction to 5th house, death can occur. This is unique to Jataka Parijata and often overlooked.", "malefic", "Timing of Events Ch.3, from Jataka Parijata"),

    # === HOUSE-SPECIFIC TIMING (pp.54-250) ===
    ("timing_marriage_7th_conditions", "Marriage timing requires: (1) Dasa of 7th lord/Venus/UL lord, (2) Double transit on 7th, (3) Narayana Dasa of 7th sign from UL",
     "Three confirmations needed for marriage timing: Vimsottari dasa must activate 7th house matters + Jupiter and Saturn must both transit 7th house or 7th lord + Narayana Dasa sign must relate to UL/DK. All three = marriage month.", "mixed", "Timing of Events Ch.7 (7th house)"),

    ("timing_career_10th_conditions", "Career change timing: (1) Dasa of 10th lord/AmK, (2) Saturn transit on 10th/10th lord, (3) Narayana Dasa activating 10th",
     "Career milestones are timed through: Vimsottari dasa of 10th lord or Amatyakaraka + Saturn's transit over natal 10th house/lord + Narayana Dasa of the sign containing 10th lord. Major promotions need all three.", "mixed", "Timing of Events Ch.10"),

    ("timing_children_5th_conditions", "Childbirth timing: (1) Dasa of 5th lord/PK/Jupiter, (2) Jupiter transit on 5th/5th lord, (3) Saptamsha (D7) confirmation",
     "Children timing: Vimsottari dasa of 5th lord or Putrakaraka or Jupiter + Jupiter's transit over 5th house/lord + D7 chart must show the same activation. Transit Jupiter in 5th is the single strongest childbirth trigger.", "mixed", "Timing of Events Ch.5"),

    ("timing_property_4th_conditions", "Property purchase timing: (1) Dasa of 4th lord, (2) Jupiter/Saturn transit on 4th, (3) Mars (property karaka) activation",
     "Property/vehicle purchase: Vimsottari dasa of 4th lord + Jupiter AND/OR Saturn transiting 4th house or aspecting 4th lord + Mars (natural karaka for property) also activated by transit or dasa.", "mixed", "Timing of Events Ch.4"),

    ("timing_education_break_4th", "Education break: 4th lord dasa + Saturn transit on 4th/5th + malefic in 4th from Moon",
     "Education interruption occurs when: Saturn restricts 4th/5th house by transit + 4th lord dasa is running with malefic antardasha + 4th from Moon is afflicted by transit malefics.", "malefic", "Timing of Events Ch.4"),

    ("timing_foreign_travel_9_12", "Foreign travel timing: 9th/12th lords activated in dasa + Rahu transit on 4th/9th/12th",
     "Foreign travel/settlement: Rahu's transit over 4th (leaving home), 9th (long travel), or 12th (foreign) during appropriate dasa period. Rahu must also be connected to 9th/12th in natal chart.", "mixed", "Timing of Events Ch.12"),

    # === NARAYANA DASA PRINCIPLES (pp.3-4) ===
    ("timing_narayana_principle", "Narayana Dasa (Rasi Dasa) determines EXTERNAL events; Vimsottari determines MENTAL state",
     "Critical distinction: Vimsottari dasa (from Moon) shows how the native PERCEIVES events = mental state. Narayana Dasa (from Lagna) shows what ACTUALLY happens in external reality. Both are needed: Narayana for events, Vimsottari for experience.", "mixed", "Timing of Events Preface pp.3-4"),

    ("timing_narayana_event_confirmation", "For any event: Narayana Dasa sign must confirm the event indicated by Vimsottari Dasa",
     "Marriage: Vimsottari says 'Venus dasha' (mental readiness for marriage) + Narayana Dasa says 'sign containing 7th lord or UL' (actual marriage event). If only one confirms, event doesn't materialize or native isn't mentally ready.", "mixed", "Timing of Events methodology"),
]

for rh, cond, desc, nature, ref in TIMING_RULES:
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

print(f'Added {len(new)} rules from Timing of Events')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nComplete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
