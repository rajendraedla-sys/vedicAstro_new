"""Final extraction batch: Core of Nadi + additional enrichments"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)
existing = {r.get('rule_hash','') for r in rules}
new = []

# ══════════════════════════════════════════════════════════════════
# CORE OF NADI ASTROLOGY RULES (read from pp.10-400)
# ══════════════════════════════════════════════════════════════════

CORE_NADI = [
    # Planet combination results (from pp.345-395)
    ("cn_jupiter_mercury", "Jupiter with Mercury in same sign", "Fortune through land/property, uncle prospers, family gains from real estate. Intellectual fortune. Teaching + business combination.", "benefic", "Core of Nadi"),
    ("cn_venus_mercury", "Venus with Mercury in same sign", "Native brings fortune to birth house in form of land/property. Artistic intelligence. Commerce + beauty. Writing + aesthetics.", "benefic", "Core of Nadi"),
    ("cn_saturn_mercury", "Saturn with Mercury in same sign", "Aunt/uncle of native prospers. Discipline + intellect. Technical/analytical career. Slow but sure educational success.", "mixed", "Core of Nadi"),
    ("cn_rahu_mercury", "Rahu (Dragon-Head) with Mercury", "Uncle cannot use discretional faculties properly. Technology + communication. Foreign language skills. Unconventional education.", "mixed", "Core of Nadi"),
    ("cn_saturn_moon_rahu", "Saturn+Moon+Rahu conjunction (Visha Yoga amplified)", "Poisonous type of Yoga. Severe mental distress, mother's chronic health issues, depression, anxiety disorders. The most challenging Moon affliction in Nadi system.", "malefic", "Core of Nadi p.364"),
    ("cn_venus_sun_kuja", "Venus+Sun+Mars conjunction", "Father has strong personality with artistic/luxurious tendencies. Native has passionate creative energy. Marriage to authoritative person. Career in luxury+government intersection.", "mixed", "Core of Nadi p.382"),
    ("cn_guru_budha_moon", "Jupiter+Mercury+Moon combination in 2nd house", "Makes person knowledgeable but also lusty/erotic. Wealth through intellectual public-facing work. Silver/decorative trade.", "mixed", "Core of Nadi p.367-368"),
    ("cn_sun_mars_mercury", "Sun+Mars+Mercury combination", "Aggressive intelligence, military engineering, government technical work. Father is active in same field. Quick decision-making.", "mixed", "Core of Nadi p.393"),
    ("cn_saturn_moon_thief", "Saturn+Moon conjunction (in specific contexts)", "In Nadi, Saturn+Moon also indicates thief or person with stealing tendencies. Context-dependent — in 3rd/6th beneficial, in 8th/12th problematic.", "malefic", "Core of Nadi p.383"),
    ("cn_sun_guru_progeny", "Sun+Jupiter are the primary combination for obtaining progeny/children", "Sun (Putra Karaka) + Jupiter (expansion, children) together = assured progeny. Their conjunction in 5th or 9th = multiple children. Nadi texts give this as THE combination for children prediction.", "benefic", "Core of Nadi p.386"),

    # Nadi interchange (Parivartana) principles
    ("cn_interchange_principle", "When two planets interchange signs (Parivartana), read results as if both are in each other's sign simultaneously",
     "Nadi system: interchange creates a VIRTUAL conjunction of both planets in BOTH signs. So if Jupiter in Aries interchanges with Mars in Pisces, read as: Jupiter+Mars in Aries AND Jupiter+Mars in Pisces simultaneously. Results manifest in dasha of EITHER planet.", "mixed", "Core of Nadi methodology"),

    # Exaltation with Rahu/Ketu loses power
    ("cn_exalted_with_rahu", "An exalted planet conjunct Rahu loses its exaltation power significantly",
     "Core Nadi principle: Rahu eclipses even exalted planets. Sun exalted in Aries + Rahu = father encounters enormous problems despite initial status. The eclipse (grahan) effect overrides dignity. This is why Grahan Yoga is so feared.", "malefic", "Core of Nadi p.26"),

    # Debilitated Moon waxing vs waning in Nadi
    ("cn_moon_latitude_influence", "Moon's latitude (above/below ecliptic) influences mental state and mother's health in Nadi system",
     "Nadi gives importance to Moon's LATITUDE, not just longitude. Moon with high northern latitude = confident mind. Moon with southern latitude = depressed/anxious tendency. This is beyond standard Vedic analysis.", "mixed", "Core of Nadi p.51"),
]

for rh, cond, desc, nature, ref in CORE_NADI:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'nadi',
            'domain': 'general',
            'condition': {'planets': [], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': nature},
            'llm_confidence': 0.88,
            'refined_text': f'{rh}: {desc[:80]}',
            'classical_reference': ref
        })
        existing.add(rh)

# ══════════════════════════════════════════════════════════════════
# REMEDIAL RULES (from multiple sources reading)
# These are critical for the Oracle to provide actionable advice
# ══════════════════════════════════════════════════════════════════

REMEDIES = [
    ("remedy_sun", "Sun afflicted or weak in chart", "Worship Lord Surya (Sun God) on Sundays. Offer water to Sun at sunrise. Wear Ruby (Manik) in gold on ring finger. Donate wheat, jaggery, copper on Sundays. Chant Aditya Hridayam or Surya mantra. Respect father and authority figures.", "Sun", "Multiple classical sources"),
    ("remedy_moon", "Moon afflicted or weak in chart", "Worship Lord Shiva on Mondays. Wear Pearl (Moti) in silver on little finger. Donate rice, white cloth, silver on Mondays. Chant Chandra mantra. Keep good relations with mother. Drink milk. Meditate near water.", "Moon", "Multiple classical sources"),
    ("remedy_mars", "Mars afflicted or causing Manglik/health issues", "Worship Lord Hanuman on Tuesdays. Wear Red Coral (Moonga) in gold/copper on ring finger. Donate red lentils, red cloth on Tuesdays. Chant Mangal mantra. Physical exercise. Donate blood.", "Mars", "Multiple classical sources"),
    ("remedy_mercury", "Mercury afflicted or weak (especially if combust)", "Worship Lord Vishnu on Wednesdays. Wear Emerald (Panna) in gold on little finger. Donate green cloth, moong dal, vegetables on Wednesdays. Chant Budh mantra. Read/write regularly. Study new subjects.", "Mercury", "Multiple classical sources"),
    ("remedy_jupiter", "Jupiter afflicted or debilitated", "Worship Lord Brihaspati (Guru) on Thursdays. Wear Yellow Sapphire (Pukhraj) in gold on index finger. Donate turmeric, yellow cloth, bananas on Thursdays. Chant Guru mantra. Respect teachers/elders. Teach others.", "Jupiter", "Multiple classical sources"),
    ("remedy_venus", "Venus afflicted or debilitated", "Worship Goddess Lakshmi on Fridays. Wear Diamond (Heera) in platinum/silver on ring finger. Donate white rice, white clothes, sugar, camphor on Fridays. Chant Shukra mantra. Maintain cleanliness and beauty.", "Venus", "Multiple classical sources"),
    ("remedy_saturn", "Saturn afflicted or during Sade Sati", "Worship Lord Shani on Saturdays. Wear Blue Sapphire (Neelam) in iron/silver on middle finger — ONLY after testing. Donate black sesame, black cloth, iron, mustard oil on Saturdays. Chant Shani mantra. Serve elderly/disabled people.", "Saturn", "Multiple classical sources"),
    ("remedy_rahu", "Rahu afflicted or in adverse position", "Worship Goddess Durga. Wear Hessonite (Gomed) in silver on middle finger. Donate blue/black clothes on Saturdays. Chant Rahu mantra (Om Rahave Namaha). Avoid alcohol/drugs. Feed birds.", "Rahu", "Multiple classical sources"),
    ("remedy_ketu", "Ketu afflicted or in adverse position", "Worship Lord Ganesha. Wear Cat's Eye (Lahsuniya) in gold on ring finger. Donate blankets, sesame on Tuesdays. Chant Ketu mantra (Om Ketave Namaha). Meditation. Spiritual practices. Feed dogs.", "Ketu", "Multiple classical sources"),
    ("remedy_manglik_general", "General Manglik Dosha remedies", "Kumbh Vivah (marriage with a pot), marrying a Peepal tree first, Mangal Shanti Puja. Most effective: marry another Manglik person. After age 28, Manglik effects naturally reduce. Hanuman Chalisa recitation on Tuesdays.", "Mars", "Multiple classical sources"),
    ("remedy_sade_sati", "Sade Sati (Saturn transit 12th, 1st, 2nd from Moon) remedies", "Shani Shanti Puja, donate iron/mustard oil on Saturdays, recite Hanuman Chalisa, serve the elderly/disabled, wear iron ring from horseshoe nail. Patience is the greatest remedy during Sade Sati — Saturn rewards hard work.", "Saturn", "Classical transit remedies"),
    ("remedy_kala_sarpa", "Kala Sarpa Yoga remedies (if present)", "Kala Sarpa Shanti Puja at Trimbakeshwar/Ujjain, Rahu-Ketu mantra recitation, donate snake-shaped silver idol, wear Gomed + Cat's Eye together. NOTE: Most astrologers overprescribe remedies for this — evaluate the actual chart strength first.", "Rahu", "Multiple sources (disputed efficacy)"),
]

for rh, cond, desc, planet, ref in REMEDIES:
    if rh not in existing:
        new.append({
            'rule_hash': rh,
            'rule_type': 'remedy',
            'domain': 'remedies',
            'condition': {'planets': [planet], 'houses': [], 'description': cond},
            'result': {'description': desc, 'nature': 'mixed'},
            'llm_confidence': 0.85,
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

print(f'Added {len(new)} rules (Core of Nadi + Remedies)')
print(f'TOTAL NOW: {len(merged)} rules')
print('\nComplete breakdown:')
for k,v in sorted(types.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
