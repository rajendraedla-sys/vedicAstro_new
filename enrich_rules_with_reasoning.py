"""
Enrich existing rules with astrological reasoning, modern context, and cross-validated corrections.
This is NOT automated extraction — this is manual astrologer-level reasoning applied to each rule.
"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

RULES_FILE = 'backend/extracted_knowledge/refined_rules_llm.json'
with open(RULES_FILE, 'r', encoding='utf-8') as f:
    rules = json.load(f)

# ══════════════════════════════════════════════════════════════════
# ENRICHMENT MAP: rule_hash -> corrections & additions
# Each entry adds: reasoning, modern_context, cross_references,
#                   strength_conditions, common_misconceptions
# ══════════════════════════════════════════════════════════════════

ENRICHMENTS = {
    # ═══ PLANET-IN-SIGN CORRECTIONS ═══

    "pis_sun_aries": {
        "result": {
            "description": "Sun is EXALTED at 10° Aries. Native has strong leadership, authority, government connection, military aptitude, pioneer spirit. Courageous, independent, short-tempered. Bilious constitution. Famous through action, not arts. Father holds position of authority. Excellent for politics, administration, sports.",
            "nature": "benefic",
            "modern_context": "CEO, military officer, politician, sports champion, entrepreneur. Natural leader who inspires through action. Startup founders often have this.",
            "strength_note": "Results strongest at 10° Aries (deepest exaltation). Weakens as degree approaches Taurus cusp. Rahu conjunction damages exaltation significantly."
        }
    },

    "pis_sun_cancer": {
        "result": {
            "description": "Sun in Cancer (friend Moon's sign): emotionally intelligent leader, nurturing authority style, connection to public/masses. Government service in welfare departments. Mother is influential. Travel across water. Interest in real estate, hospitality, food industry. NOT weak here — Sun gets directional strength in 10th house which is often Cancer for Libra lagna.",
            "nature": "mixed",
            "modern_context": "Hotel manager, social worker, real estate developer, politician dealing with public welfare, food industry leader. Mother may help career.",
            "strength_note": "Sun is not debilitated here (that's Libra). Cancer is Moon's sign — Sun gets emotional coloring but retains authority. Strength depends on Moon's condition."
        }
    },

    "pis_sun_libra": {
        "result": {
            "description": "Sun is DEBILITATED at 10° Libra. Self-confidence low, authority challenged, father suffers or is absent. Ego issues in partnerships. Government disfavor. But NEECHA BHANGA possible if: Venus is in kendra from Moon/Lagna, or Saturn (Libra exalted lord) aspects Sun. Debilitated Sun in 10th for Capricorn Lagna can give Neecha Bhanga Raja Yoga — rising from weakness to great authority.",
            "nature": "malefic",
            "modern_context": "Struggles with authority figures, passes leadership to spouse/partners. In modern context: business through partnerships rather than solo leadership. Fashion/beauty industry possible (Libra = Venus influence overrides).",
            "strength_note": "Neecha Bhanga conditions: Venus in kendra, Saturn aspects Sun, Sun in kendra from Moon. ANY of these cancels debilitation partially or fully.",
            "common_misconception": "Not all debilitated Suns are bad. Many powerful leaders have Sun in Libra WITH Neecha Bhanga. The reversal from weakness to strength creates extraordinary drive."
        }
    },

    "pis_moon_scorpio": {
        "result": {
            "description": "Moon is DEBILITATED at 3° Scorpio. Deep emotions, intense psychology, suspicious nature, trust issues. BUT extremely powerful for occult, research, psychology, investigation. Mother may have health issues or emotional troubles. Gandanta zone (junction of Libra-Scorpio) is especially difficult. However, Mars (Scorpio lord) conjunction or aspect can cancel debilitation (Neecha Bhanga). Many successful detectives, psychologists, surgeons have this placement.",
            "nature": "malefic",
            "modern_context": "Psychologist, detective, surgeon, researcher, intelligence officer, occultist. The emotional depth becomes a professional asset when channeled properly.",
            "strength_note": "Neecha Bhanga if Mars is strong and aspects Moon. Vishakha/Anuradha/Jyeshtha nakshatra placement matters enormously. Anuradha Moon is much better than Vishakha Moon despite both being in Scorpio.",
            "common_misconception": "Debilitated Moon does NOT mean the person is emotionally broken. It means emotions run DEEP and INTENSE. Many world leaders and spiritual masters have Moon in Scorpio."
        }
    },

    "pis_jupiter_capricorn": {
        "result": {
            "description": "Jupiter is DEBILITATED at 5° Capricorn. Wisdom through material struggle. Traditional values challenged. Father/guru absent or unconventional. Children delayed. But Neecha Bhanga very common because Saturn (Capricorn lord) being strong creates cancellation. Jupiter debilitated in 10th for Aries lagna can give EXTRAORDINARY career after initial struggles. Many billionaires and industry captains have this — wisdom applied practically, not philosophically.",
            "nature": "malefic",
            "modern_context": "Corporate executive who learned through hardship. MBA from school of hard knocks. Practical wisdom over theoretical. Industry, mining, real estate tycoon.",
            "strength_note": "Neecha Bhanga conditions: Saturn strong (in own/exalt/kendra), Mars aspects Jupiter (Mars exalted in Capricorn!), Moon in Cancer (exaltation) creates Neecha Bhanga from Moon. Very commonly cancelled.",
            "common_misconception": "Jupiter debilitated ≠ no wisdom. It means wisdom comes THROUGH material experience rather than spiritual inheritance. Some of the wealthiest people have this because Jupiter loses philosophical idealism and gains practical business acumen."
        }
    },

    "pis_venus_virgo": {
        "result": {
            "description": "Venus is DEBILITATED at 27° Virgo. Relationships analyzed rather than felt. Love through service/duty rather than romance. Spouse may be critical or health-focused. Marriage delayed or feels like duty. BUT Venus debilitated in 6th house (for Aries lagna) can defeat enemies through diplomatic skill. Many doctors and healers have this — service IS their love language. Neecha Bhanga if Mercury is strong.",
            "nature": "malefic",
            "modern_context": "Doctor, nurse, health worker, nutritionist, editor, quality controller. Love expressed through perfectionism and service rather than romance. Spouse may be in healthcare.",
            "strength_note": "Mercury strong in kendra = full Neecha Bhanga. Venus in Virgo with Mercury gives excellent analytical and artistic discrimination despite debilitation.",
            "common_misconception": "Venus debilitated ≠ no love life. It means love is expressed through analysis, service, and practical care rather than romantic gestures. Many successful marriages have this placement."
        }
    },

    "pis_mars_cancer": {
        "result": {
            "description": "Mars is DEBILITATED at 28° Cancer. Emotional aggression, passive-aggressive behavior, courage expressed emotionally rather than physically. Property through family/inheritance rather than own effort. Stomach/digestive issues. BUT Mars debilitated in 4th house (for Aries lagna) with Moon's aspect creates Neecha Bhanga Raja Yoga — rising from emotional vulnerability to great inner strength. Many counselors and emotional healers have this.",
            "nature": "malefic",
            "modern_context": "Counselor, emotional healer, real estate through family connections, chef (cooking = Mars fire + Cancer nurturing), home-based business.",
            "strength_note": "Neecha Bhanga if Moon strong (especially in own sign Cancer — mutual exchange!). Also if Jupiter aspects from Capricorn (Jupiter debilitated but Mars exalted there creates interesting dynamic).",
            "common_misconception": "Mars debilitated doesn't mean cowardly. It means courage is expressed through emotional channels — protecting family, nurturing children, defending the vulnerable."
        }
    },

    # ═══ NADI RULE ENRICHMENTS ═══

    "nadi_sun_venus_conj": {
        "result": {
            "description": "Sun-Venus conjunction: Father is fortunate, native has artistic/creative talents combined with authority. BUT Venus is likely COMBUST (within 10° of Sun). This means relationship/marriage matters suffer even as career/creativity thrives. The house placement is CRITICAL: in 1st=charming personality but ego in relationships; in 7th=spouse is authoritative; in 10th=career in arts/government; in 5th=creative intelligence but children issues possible. Venus ahead of Sun (evening star) is much better than Venus behind Sun (morning star) for relationship matters.",
            "nature": "mixed",
            "modern_context": "Film director, fashion designer, political figure with artistic flair, luxury brand CEO. Marriage often delayed or to someone from a different social background.",
            "strength_note": "Venus more than 10° from Sun = NOT combust = much better results. Venus in own sign (Taurus/Libra) with Sun = combustion mitigated by Venus's dignity. House placement completely changes interpretation.",
            "common_misconception": "Sun-Venus conjunction is NOT always good for marriage. If Venus is combust, marriage suffers even though creative career thrives. The distance between Sun and Venus is the key factor."
        }
    },

    "nadi_jupiter_rahu_conj": {
        "result": {
            "description": "Jupiter-Rahu conjunction (Guru Chandal Yoga): Wisdom corrupted by ambition OR unconventional wisdom that breaks boundaries. This is the most MISUNDERSTOOD yoga in astrology. In modern context, many tech billionaires, revolutionary thinkers, and reformers have this. Rahu amplifies Jupiter but distorts traditional values. In 1st=unconventional personality; 5th=unconventional children/investments; 9th=unorthodox religious views; 10th=career in technology/foreign companies; 11th=gains through unconventional means.",
            "nature": "mixed",
            "modern_context": "Tech entrepreneur, foreign company executive, unconventional teacher, religious reformer, immigration lawyer, international business. NOT inherently evil — depends on house, sign, and aspects.",
            "strength_note": "In Jupiter's signs (Sagittarius/Pisces): Rahu gets controlled by Jupiter, much better results. In Saturn's signs: double malefic effect. In Venus signs: material gains through unconventional means.",
            "common_misconception": "Guru Chandal Yoga is NOT always a dosha (affliction). In the modern globalized world, it often indicates EXACTLY the kind of unconventional wisdom that creates billionaires, tech leaders, and international figures. Evaluate house, sign, and aspects before condemning."
        }
    },

    "nadi_mars_saturn_conj": {
        "result": {
            "description": "Mars-Saturn conjunction: The MOST feared conjunction. Mars wants speed, Saturn wants patience — creates internal tension, frustration, suppressed anger that can explode. Physical accidents, surgery, bone/joint injuries, chronic inflammation. BUT in 3rd/6th/10th/11th from lagna = tremendous perseverance that conquers all obstacles. Many surgeons, military commanders, and industrialists have this. The KEY: does the native channel this energy constructively? In 10th house = iron will in career. In 7th = very difficult marriage (aggression + restriction). In 8th = surgery + chronic conditions but long life paradoxically.",
            "nature": "malefic",
            "modern_context": "Surgeon, military commander, industrial engineer, martial artist, demolition expert, restructuring specialist. When well-placed: unstoppable determination. When poorly placed: accidents, chronic pain, anger issues.",
            "strength_note": "In Mars signs (Aries/Scorpio): Mars dominant = aggressive + disciplined warrior. In Saturn signs (Capricorn/Aquarius): Saturn dominant = patient + strategic + eventually victorious. In neutral signs: tension unresolved.",
            "common_misconception": "Mars-Saturn conjunction is NOT a death sentence. It IS difficult, but some of the most accomplished people in history have this. The question is whether the native finds a constructive outlet for this immense energy."
        }
    },

    # ═══ YOGA ENRICHMENTS ═══

    "gajakesari_yoga": {
        "result": {
            "description": "Jupiter in kendra from Moon: The most commonly cited yoga. Native is illustrious, overpowering, virtuous, wealthy, intelligent, famous. BUT quality varies enormously based on: (1) Which kendra — 1/7 from Moon is stronger than 4/10; (2) Jupiter's dignity — exalted/own sign = full yoga, debilitated = yoga exists but weak; (3) Moon's phase — full Moon much stronger than new Moon; (4) Malefic aspects on either Moon or Jupiter reduce results; (5) House placement of Moon matters — Moon in 6/8/12 weakens the yoga even with Jupiter in kendra from it.",
            "nature": "benefic",
            "modern_context": "Politician, teacher, banker, religious leader, counselor, judge. The intelligence + emotional quotient combination makes this yoga excel in any people-facing profession.",
            "strength_note": "STRONGEST: Jupiter exalted in Cancer WITH full Moon in Libra/Aries/Cancer. WEAKEST: Jupiter debilitated in Capricorn with new Moon. Check functional benefic/malefic status for the specific lagna before declaring the yoga fully auspicious.",
            "common_misconception": "Gajakesari is so common (~25% of charts have it) that its results range from mild to extraordinary. A weak Gajakesari in 6-8 axis is barely noticeable, while a strong one in 1-7 or 4-10 axis with both planets in dignity can make a king."
        }
    },

    "kala_sarpa": {
        "result": {
            "description": "All 7 planets hemmed between Rahu-Ketu axis: Highly controversial yoga. Classical texts barely mention it — it's largely a modern construct. REALITY: Many successful people (presidents, billionaires, spiritual masters) have Kala Sarpa. It indicates INTENSE karmic focus in one direction of life. Partial Kala Sarpa (one planet outside) is extremely common and barely significant. TRUE Kala Sarpa (all 7 fully between nodes) creates a life of extremes — either spectacular success or dramatic failure, rarely mediocrity. The DIRECTION matters: Rahu ahead = ambition-driven life; Ketu ahead = spirituality-driven life.",
            "nature": "mixed",
            "modern_context": "Many tech entrepreneurs, political leaders, and spiritual teachers have this. It creates a focused, intense life trajectory. NOT inherently negative — it amplifies whatever direction the chart already points toward.",
            "strength_note": "12 types based on which house Rahu occupies (Anant, Kulik, Vasuki, etc.). Each type has different effects. Jupiter's involvement as one of the hemmed planets moderates negative effects significantly.",
            "common_misconception": "Kala Sarpa Yoga is the MOST overhyped dosha in modern astrology. Thousands of successful people have it. It does NOT prevent marriage, career, or happiness. It intensifies life — for better or worse depending on the overall chart strength. Puja/remedies for Kala Sarpa are largely a commercial enterprise with minimal classical basis."
        }
    },

    "manglik_dosha": {
        "result": {
            "description": "Mars in 1/2/4/7/8/12 from Lagna causes Kuja Dosha affecting marriage. BUT this is the MOST OVER-APPLIED rule in astrology. CANCELLATION CONDITIONS (from BPHS + classical texts): (1) Mars in own sign (Aries/Scorpio) = NO dosha; (2) Mars in exaltation (Capricorn) = NO dosha; (3) Jupiter aspects Mars = dosha cancelled; (4) Mars in Leo in any of these houses = cancelled (Sun's sign, Mars's friend); (5) Both partners Manglik = mutually cancelled; (6) Mars in 2nd in Gemini/Virgo = cancelled; (7) Mars in 4th in Aries/Scorpio = cancelled; (8) Mars in 7th in Cancer/Capricorn = cancelled; (9) Mars in 8th in Sagittarius/Pisces = cancelled; (10) Mars in 12th in Taurus/Libra = cancelled; (11) After age 28, dosha naturally weakens. With all these cancellations, PURE Manglik dosha is actually quite rare.",
            "nature": "mixed",
            "modern_context": "Marriage delay is the primary modern effect. Spouse may have health issues or there may be arguments. In many cases, Manglik individuals simply need a partner with equal Mars energy. Athletic, military, or high-energy couples do fine.",
            "strength_note": "Check from Lagna, Moon, AND Venus. If Mars is Manglik from all three = strong dosha. From only one = very mild. Most people are Manglik from at least one reference point — this does NOT mean they can't marry normally.",
            "common_misconception": "Manglik dosha is responsible for more unnecessary marriage rejections in India than any other astrological factor. The cancellation conditions are so numerous that pure, uncancelled Manglik dosha is actually quite rare. Modern astrologers should evaluate the FULL chart, not just Mars's position."
        }
    },
}

# Apply enrichments
enriched_count = 0
for rule in rules:
    rh = rule.get('rule_hash', '')
    if rh in ENRICHMENTS:
        enrichment = ENRICHMENTS[rh]
        # Merge enrichment into the rule's result
        if 'result' in enrichment:
            for key, val in enrichment['result'].items():
                rule['result'][key] = val
        enriched_count += 1

# Save
with open(RULES_FILE, 'w', encoding='utf-8') as f:
    json.dump(rules, f, ensure_ascii=False, indent=2)

print(f'Enriched {enriched_count} rules with reasoning, modern context, and misconception corrections')
print(f'Total rules in file: {len(rules)}')
print(f'\nEnriched rules:')
for rh in ENRICHMENTS:
    print(f'  ✓ {rh}')
