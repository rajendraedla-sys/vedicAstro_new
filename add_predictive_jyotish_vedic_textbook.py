"""Rules from Predictive Jyotish (Kedaar) + Vedic Astro Textbook - read pages carefully"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# AVASTHA (PLANET STATE) RULES — Predictive Jyotish pp.61-78
# These determine HOW MUCH of a planet's promise actually manifests
# ══════════════════════════════════════════════════════════════════

AVASTHA = [
    # Baladi Avastha (age state based on degree in sign)
    ("avastha_bal_infant", "Planet in 0-6° in odd sign (or 24-30° in even sign) = Infant/Bal state",
     "Planet gives only 25% of its results. Like a baby — promise exists but cannot manifest fully. Events related to this planet are delayed or weak.", "mixed"),
    ("avastha_kumar_youthful", "Planet in 6-12° in odd sign (or 18-24° in even sign) = Youthful/Kumar state",
     "Planet gives 50% of its results. Growing strength. Events begin to manifest but not at full power.", "mixed"),
    ("avastha_yuva_adolescent", "Planet in 12-18° in odd sign (or 12-18° in even sign) = Adolescent/Yuva state",
     "Planet gives 100% of its results. FULL STRENGTH. This is the peak — all promises manifest completely. Best degree range for any planet.", "benefic"),
    ("avastha_vriddha_old", "Planet in 18-24° in odd sign (or 6-12° in even sign) = Old/Vriddha state",
     "Planet gives 50% of its results. Declining strength. Events happen but with reduced intensity.", "mixed"),
    ("avastha_mrit_dead", "Planet in 24-30° in odd sign (or 0-6° in even sign) = Dead/Mrit state",
     "Planet gives 0% of its results. The planet is effectively dead — its promises do NOT manifest. Events denied or completely blocked.", "malefic"),

    # Deepadi Avastha (dignity-based state)
    ("avastha_deepta_exalted", "Planet in exaltation sign = Deepta (blazing) state",
     "Bestows kingdom, authority, fame, power. Maximum positive results. The planet shines brightest. Its dasa period is the most prosperous.", "benefic"),
    ("avastha_swastha_own", "Planet in own sign = Swastha (comfortable) state",
     "Results in sound health, wealth, reputation, happiness. The planet is at home — comfortable and productive. Natural positive expression.", "benefic"),
    ("avastha_mudit_friend", "Planet in friend's sign = Mudit (happy) state",
     "Showers happiness, luxury, conveyances, good dress, fame. The planet is happy and gives generous results. Good for relationships.", "benefic"),
    ("avastha_shanta_moolatrikona", "Planet in Moolatrikona = Shanta (peaceful) state",
     "The planet showers happiness and peace. Spiritual and material balance. One of the best positions for sustained, peaceful growth.", "benefic"),
    ("avastha_dukhi_enemy", "Planet in enemy sign = Dukhi (sorrowful) state",
     "Destroys the good results of the bhava it occupies. Creates obstacles. Its dasa brings disappointment in the areas it governs.", "malefic"),
    ("avastha_deena_combust", "Planet combust (too close to Sun) = Deena (helpless) state",
     "Shows fall from position, enmity, obstacles, loss. The planet loses its identity — overwhelmed by Sun's energy. Its significations suffer.", "malefic"),
    ("avastha_vikal_defeated", "Planet in planetary war (graha yuddha) and lost = Vikal (disabled) state",
     "During own dasa: family disgrace, quarrels, misery. The planet has been defeated and cannot deliver its promises properly.", "malefic"),
    ("avastha_khala_debilitated", "Planet in debilitation = Khala (wicked) state",
     "Causes quarrels, losses, aimless wandering, separation from loved ones. The planet acts contrary to its nature — gives opposite results.", "malefic"),
    ("avastha_kopa_retrograde", "Planet retrograde = Kopa (angry) state",
     "Results in quarrels, mental agony, enmity with friends and relatives. The planet's energy is internalized and expressed with frustration. BUT can give very strong results when it does manifest.", "mixed"),

    # Percentage of results by dignity
    ("dignity_percentage_exalted", "Exalted planet gives 100% of positive results of houses it rules",
     "An exalted planet delivers its full promise. All houses it lords will prosper during its dasa. The native fully enjoys those life areas.", "benefic"),
    ("dignity_percentage_moolatrikona", "Moolatrikona planet gives 75% of results",
     "Strong but slightly below exaltation. The dominant sign of ownership — most texts consider Moolatrikona stronger than own sign for lordship effects.", "benefic"),
    ("dignity_percentage_own", "Own sign planet gives 50% of results",
     "Comfortable but not extraordinary. The planet functions naturally without stress. Reliable but not spectacular results.", "benefic"),
    ("dignity_percentage_friend", "Friendly sign planet gives 25% of results",
     "Supported but limited. The planet gets cooperation from the sign lord but cannot fully express its nature. Moderate results.", "mixed"),
    ("dignity_percentage_neutral", "Neutral sign planet gives 12.5% of results",
     "Neither helped nor hindered. The planet must rely entirely on its own strength and aspects for results.", "mixed"),
    ("dignity_percentage_enemy", "Enemy sign planet gives negative results",
     "The planet's results are reversed or blocked. Instead of benefiting, it may harm the houses it rules. Its dasa is challenging.", "malefic"),
    ("dignity_percentage_debilitated", "Debilitated planet gives 0% positive results (or negative)",
     "The planet cannot deliver its promises AT ALL. Its dasa period brings the opposite of what it should give. Neecha Bhanga can rescue this.", "malefic"),
]

for rh, cond, desc, nature in AVASTHA:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'dignity',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Predictive Jyotish (Kedaar) Ch.4 pp.61-78 + BPHS'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# BALARISHTA CANCELLATION RULES — Predictive Jyotish pp.160-161
# When early death combinations are CANCELLED
# ══════════════════════════════════════════════════════════════════

BALARISHTA_CANCEL = [
    ("balarishta_cancel_jupiter_lagna", "Powerful Jupiter in Lagna cancels Balarishta", "Even if death-in-childhood combinations exist, strong Jupiter in 1st house protects the child. Jupiter is the greatest protector.", "benefic"),
    ("balarishta_cancel_lagna_strong", "Lagna and Lagna lord powerfully situated + aspected by benefics", "Strong lagna overcomes early death combinations. The body's vitality defeats the affliction.", "benefic"),
    ("balarishta_cancel_full_moon", "Full Moon in beneficial sign with good aspects weakens Balarishta", "Strong Moon = strong mind = will to survive. Full Moon in a benefic's sign with benefic aspects = child protected.", "benefic"),
    ("balarishta_cancel_mercury_venus_jupiter", "Strong Mercury, Venus, or Jupiter is antidote for Balarishta", "Any one of these three natural benefics in strong position cancels early death danger.", "benefic"),
    ("balarishta_cancel_moon_benefics", "Full Moon hemmed between benefics (Subha Kartari on Moon)", "No immediate danger to child when Moon is protected by benefics on both sides.", "benefic"),
    ("balarishta_cancel_moon_jupiter_kendra", "Full Moon aspects Lagna with Jupiter in Kendra", "Jupiter in angular house + Full Moon aspecting Lagna = double protection for child's life.", "benefic"),
    ("balarishta_cancel_moon_exalt_venus", "Moon in exaltation aspected by Venus, or Moon's sign lord in Lagna aspected by benefics", "Moon's strength through exaltation + Venus/benefic support = child protected from early death.", "benefic"),
]

for rh, cond, desc, nature in BALARISHTA_CANCEL:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'yoga',
            'domain': 'health',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.90,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Predictive Jyotish (Kedaar) pp.160-161'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# BTR (Birth Time Rectification) PRINCIPLES — pp.81-100
# ══════════════════════════════════════════════════════════════════

BTR = [
    ("btr_tattwa", "Tattwa (element) at birth time determines Lagna element: Prithvi(earth)=earth signs, Jal(water)=water signs, Agni(fire)=fire signs, Vayu(air)=air signs, Akash(ether)=dual signs",
     "If the querent arrives during Prithvi Tattwa, Lagna should be in an earth sign (Taurus/Virgo/Capricorn). This is a quick BTR check. If Lagna doesn't match the Tattwa at birth, the birth time may be wrong.", "mixed"),
    ("btr_nadi_check", "Nadi of birth star should match: Adi (Vata)=first 9 stars, Madhya (Pitta)=middle 9 stars, Antya (Kapha)=last 9 stars",
     "The Nadi system provides a cross-check for birth time. The native's constitution should match their Moon nakshatra's Nadi classification.", "mixed"),
    ("btr_event_verification", "Most reliable BTR: match known life events to dasha periods",
     "The ONLY reliable BTR method: take 3-5 known events (marriage, child birth, job change) with exact dates. Calculate if the current birth time's dasha system produces those events in the correct periods. If not, adjust birth time until dashas match events. PVR Narasimha Rao considers this the gold standard.", "mixed"),
]

for rh, cond, desc, nature in BTR:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'timing',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.85,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Predictive Jyotish (Kedaar) Ch.6 pp.81-100'
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# GANDANTA RULES — Predictive Jyotish p.21
# ══════════════════════════════════════════════════════════════════

GANDANTA = [
    ("gandanta_cancer_leo", "Birth at junction of Cancer-Leo (Ashlesha-Magha nakshatra boundary)",
     "Gandanta birth — considered inauspicious. The water-fire sign junction creates karmic intensity. Shanti Puja recommended. Native may face health issues in childhood but often becomes spiritually advanced later.", "malefic"),
    ("gandanta_scorpio_sagittarius", "Birth at junction of Scorpio-Sagittarius (Jyeshtha-Mula nakshatra boundary)",
     "Most dangerous Gandanta. The death-transformation junction. Father may face problems. Native needs strong Jupiter protection. This is the Abhukta Mula dosha — first pada of Mula is especially feared.", "malefic"),
    ("gandanta_pisces_aries", "Birth at junction of Pisces-Aries (Revati-Ashwini nakshatra boundary)",
     "Water-fire junction. Ending-beginning karma. Past life completion meeting new incarnation. Can be powerful for spiritual natives but challenging for material pursuits.", "mixed"),
    ("gandanta_abhukta_mula", "Moon in first 48 minutes (0°-0°48') of Mula nakshatra = Abhukta Mula",
     "Considered very dangerous for father's health/life. Classical remedy: father should not see the child's face for 8 days after birth. Modern interpretation: father may face health crisis around child's birth. Remedial puja essential.", "malefic"),
]

for rh, cond, desc, nature in GANDANTA:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'yoga',
            'domain': 'health',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': 'Predictive Jyotish (Kedaar) p.21 + BPHS + Phaladeepika'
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

print(f'Added {len(new)} rules (Avasthas + Balarishta + BTR + Gandanta)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nComplete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
