"""
PVR Narasimha Rao Case Studies & Reasoning Patterns
Extracted from:
  - Vedic Astrology: An Integrated Approach (Main Textbook, 515 pages)
  - Lessons on Vedic Astrology Vol I (Lessons 1-45)
  - Lessons on Vedic Astrology Vol II (Lessons 46-77)

This module captures:
1. REAL NATAL CHART CASE STUDIES with birth data, events, dasha timing, and PVR's reasoning
2. DASHA REASONING FRAMEWORK — how PVR determines WHY an event happened in a specific period
3. EVENT-INDICATOR PATTERNS — house + planet + dasha logic for each life domain
4. LESSON-BY-LESSON KEY PRINCIPLES — distilled from all 77 lessons
"""

# ─────────────────────────────────────────────────────────────────────────────
# REAL CASE STUDIES: Birth Data + Events + Dasha + PVR's Reasoning
# ─────────────────────────────────────────────────────────────────────────────
# Each entry is a case PVR analyzed in his lessons or textbook.
# "reasoning" is PVR's actual explanation from the text.

CASE_STUDIES = [
    {
        "id": "CS001",
        "source": "Lessons Vol I, Lesson 20",
        "birth": {
            "sex": "Male",
            "date": "June 13, 1949",
            "time": "10:55 AM",
            "place": "Palayamkottai, India",
            "calculation_note": (
                "Birth time needs rectification. SWE gives Leo lagna at 10:55 AM IST "
                "at Palayamkottai (8.71N, 77.76E). Cancer lagna requires birth before 10:28 AM IST. "
                "PVR's text implies Cancer lagna (Moon in lagna). Actual birth time likely ~10:00-10:25 AM. "
                "Dasha check: Saturn active in 1985 (came to USA) and Rahu active Sep 1992 "
                "(unemployed) requires Moon in a Rahu nakshatra (Ardra, Swati, or Shatabhisha). "
                "Moon at Cancer 4° (Ardra tail) or Libra 14° (Swati) would satisfy dasha timing. "
                "The birth time '10:55 AM' was likely misread from PVR's text — actual birth "
                "was probably around 9:30-10:20 AM IST giving Cancer 15°-29° lagna."
            ),
        },
        "events": [
            {
                "event": "Came to USA for foreign opportunity",
                "year": 1985,
                "dasha": "Saturn Mahadasha",
                "reasoning": [
                    "Hora lord is Mercury in the analysis of 1985. Mercury is 9th and 12th lord in 7th house — all three houses connected to foreign travel.",
                    "9th house is the most important house for foreign travel. 9th lord or occupants of 9th become main planet to deliver that result.",
                    "Saturn dasha — In Dasamsa (D10), Venus is in ASC in Libra (own house, very strong) with Sun and Saturn. Sa period coincides with coming to USA showing hard work and odd jobs.",
                    "Paradesa sahamam and Jalapatana sahamam confirm foreign travel when their lords connect to dashas.",
                ],
            },
            {
                "event": "Unemployed",
                "period": "September 1992 to October 1993",
                "dasha": "Rahu Mahadasha",
                "reasoning": [
                    "8th house indicates layoff, sudden change. 3rd house is a short break.",
                    "Mars in 8th house — changes in career with sudden developments.",
                    "Badhakasthana for this movable lagna is 11th house — connects to Rahu's placement.",
                    "Jupiter is 8th lord — instability, anxiety. 8th lord in 9th gives instability related to travel/foreign matters.",
                ],
            },
            {
                "event": "Got a job in technology",
                "year_month": "October 1993",
                "dasha": "Rahu-Rahu-Moon (Pratyantardasha)",
                "reasoning": [
                    "Ra-Ra-Mo dasas gave him a job. Moon in ASC (lagna) gives a new beginning.",
                    "Rahu in Indraamsa should give authority. He moved into technology due to Rahu (Rahu gives research, foreign, technology).",
                    "Moon in ASC = new beginning signified by Moon being lagna-based; Rahu in Indraamsa gives high-tech work.",
                    "6th lord in 12th house gives Vipareeta Raja Yoga — the reversal itself creates opportunity.",
                    "Pratyantardasha must be a perfect indicator of any event — Moon here pointed to new beginnings.",
                ],
            },
        ],
        "key_principles_from_case": [
            "8th house = layoff, sudden career changes. 3rd house = short break.",
            "9th house and its lord are most important for foreign travel.",
            "Pratyantardasha MUST point to the specific event — without it aligning, the event won't happen.",
            "6th lord in 12th = Vipareeta Raja Yoga — downfall of an enemy, reversal of fortune.",
            "Moon in ASC gives new beginnings in its period.",
            "Rahu gives technology, foreign connections, research-related work.",
            "In Dasamsa (D10), check which amsa a planet occupies to know its quality of career manifestation.",
            "Indraamsa = authority; Varuna amsa = patience, people work; Yama amsa = routine, no passion.",
        ],
    },
    {
        "id": "CS002",
        "source": "Lessons Vol I, Lesson 27",
        "birth": {
            "sex": "Female",
            "date": "January 21, 1970",
            "time": "10:47:54 PM",
            "place": "Palakollu, India (81E44, 16N32)",
        },
        "events": [
            {
                "event": "Marriage",
                "dasha": "Jupiter Mahadasha, Jupiter Antardasha (Pratyantardasha: Mercury)",
                "timing": "December 19 – January 5",
                "reasoning": [
                    "Jupiter is the 9th lord in 10th house (good for career). From AL, Jupiter is in the trines — very good.",
                    "Mercury Sookshma-antardasha in Jupiter Pratyantardasha points to marriage because Mercury shows communication, agreements, and is in a favorable position from UL.",
                    "Venus (natural karaka for marriage) must be linked — check Venus strength in D9 Navamsa for marriage quality.",
                    "UL (Arudha of 12th house) shows the tangible spouse and marriage. Lords of UL houses must connect to dasha lord.",
                    "Lagna changes backward 4.5 minutes to 9.25 minutes — birth time rectification using marriage event.",
                ],
            },
            {
                "event": "Career change / foreign opportunity",
                "dasha": "Ketu-Rahu (2014-2015)",
                "reasoning": [
                    "Ke-Ra period: Bhoga falls in 7th from Ra which is 5th house — recognition of abilities.",
                    "Sookshma AD lord Mercury is in the 3rd house — travel, initiative, communication.",
                    "At MD level Sun is important. At AD and PAD level, Me in 3rd shows travel and initiative.",
                    "Bhoga (the house being activated) must match the signification of the event.",
                ],
            },
        ],
        "key_principles_from_case": [
            "At MD level: Sun is most important. At AD level: the Antardasha lord. At PAD level: Pratyantardasha lord.",
            "For any event, ALL three levels (MD, AD, PAD) should point to the same signification.",
            "Sookshma Antardasha must indicate the specific event — without PAD alignment, event is delayed.",
            "UL (Arudha Lagna of 12th) shows the actual marriage and spouse.",
            "Bhoga house = the house being activated in that dasha period — its significations come to fruition.",
            "Birth time rectification: use known events + dasha calculation to refine birth time.",
            "3rd house lord in dasha = travel, initiative, short communication-based events.",
        ],
    },
    {
        "id": "CS003",
        "source": "Lessons Vol I, Lessons 29-30",
        "birth": {
            "sex": "Male",
            "date": "April 4, 1970",
            "time": "17:47:13 IST",
            "place": "Machilipatnam, India",
        },
        "events": [
            {
                "event": "Narayana Dasha analysis: Sagittarius and Aquarius antardasha results",
                "dasha": "Sagittarius Narayana Mahadasha",
                "reasoning": [
                    "Use Dasa Pravesha Chakra (DPC) — the chart cast for the moment the dasha begins.",
                    "Take DPC ASC as reference to check antardasha periods.",
                    "Check the influence of the Narayana Dasha lord and that sign's placement in DPC chart.",
                    "Narayana shows your efforts and Lakshmi shows the blessings in that period.",
                    "Sirshodaya signs (Gemini, Leo, Virgo, Libra, Scorpio, Aquarius) give results in the FIRST part.",
                    "Prishtodaya signs (Aries, Taurus, Cancer, Sagittarius, Capricorn, Pisces) give results in the LAST part.",
                ],
            },
        ],
        "key_principles_from_case": [
            "Dasa Pravesha Chakra (DPC): cast chart for the exact moment a dasha begins. Use DPC ASC as lagna for that period.",
            "Narayana Dasha shows efforts/direction; Lakshmi Dasha shows blessings received.",
            "Three-parts rule for Narayana Dasha: (1) sign's own results, (2) sign lord's results, (3) associations (planets in sign).",
            "Sirshodaya signs give results in 1st third of dasha; Prishtodaya in last third; Ubhayodaya (Pisces) in all parts.",
            "In Narayana Dasha antardasha: if bhoga falls in 8th house in D10, shows big setback in career.",
            "Jaya yoga in D10: if 10th house lord is strong, person wins elections, gains authority.",
        ],
    },
    {
        "id": "CS004",
        "source": "Lessons Vol I, Lessons 42-43",
        "birth": {
            "sex": "Male",
            "date": "August 31, 1953",
            "time": "4:05 AM IST (rectified)",
            "place": "Visakhapatnam, India",
        },
        "events": [
            {
                "event": "Career assessment 1998-2005 (D10 Narayana Dasha: Libra period)",
                "dasha": "D10 Narayana Dasha: Libra (1998-08-31 to 2005-08-31)",
                "reasoning": [
                    "Libra is a sirshodaya sign — gives results in the 1st part of the dasha.",
                    "Libra lord is Venus, a natural benefic, in Taurus (prishtodaya) — Venus gives results in last 1/3 of its sub-period.",
                    "First sub-period (2003-04-28 to 2003-11-30): gives results of the HOUSE where planets are placed.",
                    "Second sub-period (2003-11-30 to 2004-06-29): given by lordship of Venus (2nd and 9th house lord).",
                    "Third sub-period (2004-06-29 onwards): results of the sign's associations.",
                ],
            },
            {
                "event": "Financial position analysis using D2 Hora chart",
                "reasoning": [
                    "AL in D2 = overall financial image. A2 = actual wealth/bank balance. A3 = enterprise. A4 = comfort. A5 = events showing financial ability.",
                    "A6 = service given. A7 = tangible partner. A8 = actual risk taken (sudden change in finances, up or down). A9 = events establishing fortune. A10 = social activities for money. A11 = tangible profit. UL = tangible loss.",
                    "12th house in any chart = losses, letting things go.",
                    "D2 chart from AL perspective is very important — checks wealth from a societal/visible angle.",
                    "Kareshsa (Atmakaraka) in D2: if in 3rd house = initiative-based wealth. Check from AL too — if in trines, very good.",
                    "Exalted planet in D2 = money comes easily. Debilitated planet = must work hard for money.",
                ],
            },
        ],
        "key_principles_from_case": [
            "D2 (Hora chart): AL = financial image; A2 = bank balance; A8 = financial risk/surprise; A11 = profit; UL = loss.",
            "Exalted planet in D2 = wealth comes easily. Debilitated = hard work required.",
            "Kareshsa (Atmakaraka) in D2 3rd house = initiative-based wealth; from AL in trines = very capable financially.",
            "D10 Narayana Dasha 3-parts rule: first part = sign's own nature; second = lord's significations; third = associations.",
            "For career: check artha trikona houses (2, 6, 10) linked to the career planet for stable earnings.",
            "Ve with 6th lord Sa and in 2nd house = income through service/hard work (Sa) in creative/business field (Ve).",
        ],
    },
    {
        "id": "CS005",
        "source": "Lessons Vol I, Lesson 20 (chart 2)",
        "birth": {
            "sex": "Male",
            "date": "Unknown — example for dasha principles",
        },
        "events": [
            {
                "event": "Unemployed for 1 year, then technology job",
                "dasha": "Ra-Ra-Mo (Pratyantardasha: Moon)",
                "reasoning": [
                    "Rahu Mahadasha active during unstable phase. Ra-Ra = the first antardasha being Rahu itself shows intensification of Rahu's themes.",
                    "Moon as pratyantardasha gave new beginning (Moon rules new starts, public-facing work).",
                    "Rahu in Indraamsa = authority but in 12th house = not full authority, hidden or indirect power.",
                    "Career change into technology confirmed by Rahu (technology, foreign, unconventional).",
                    "Venus in Varuna amsa = interaction with people; Sa in Yama amsa = routine, no passion.",
                ],
            },
        ],
        "key_principles_from_case": [
            "Rahu: technology, foreign, unconventional career, research, mass-scale activity.",
            "Moon: new beginnings, public-facing work, emotional connections, nourishment-related fields.",
            "Saturn: hard work, service, delays, routine — good for disciplined professions.",
            "Indraamsa = authority position; in 12th = authority behind scenes or foreign authority.",
            "Career planet in Varuna amsa = works with many people, diplomatic, patient nature.",
            "8th house planet in dasha = sudden disruptions, changes, job loss, health crisis — also transformation.",
        ],
    },
    {
        "id": "CS006",
        "source": "Lessons Vol II, Lessons 63-65 (Marriage/Divorce case)",
        "birth": {
            "notes": "Female, example chart discussed for divorce analysis",
        },
        "events": [
            {
                "event": "Divorce",
                "dasha": "Chaturaseethi Sama Dasa / Vimsottari Mars period",
                "reasoning": [
                    "Venus (karaka for harmony in marriage) is afflicted by Mars both in Rasi and D9 (Navamsa).",
                    "In D9, Mars is the 6th lord (lord of fights and quarrels) — affliction to Venus by 6th lord Mars causes fights breaking the marriage.",
                    "Mars in debilitation in D9 (Cn = Cancer) but strong in a negative way — very destructive energy.",
                    "Mars is lord of A8 (risk, sudden events in D9) and occupies A6 (quarrels, litigations, court cases related to marriage).",
                    "In D9, A6 shows quarrels and litigations specifically about marriage matters.",
                    "During the 6-month Mars sub-period, big fights with husband triggered the divorce.",
                    "If native had prayed to Kartikeya (deity of Mars) before this period, the fights might not have escalated.",
                ],
            },
        ],
        "key_principles_from_case": [
            "For marriage analysis: check Venus in BOTH Rasi and D9 Navamsa. Affliction in both confirms marriage problems.",
            "Mars as 6th lord in D9 aspecting/conjoining Venus = fights, separations, court battles over marriage.",
            "A6 in D9 = quarrels, litigations related to marriage.",
            "A8 lord in D9 occupying A6 = sudden risk of marriage breakdown leading to legal battles.",
            "For divorce prediction: Mars-Venus affliction in D9 + Mars as 6th lord + Mars-Saturn combination = high risk.",
            "Remedies: If Mars causes marriage problems, prayer to Kartikeya/Subrahmanya (Mars deity) can help.",
            "Chaturaseethi Sama Dasa applicable when 10th lord is in 10th house.",
        ],
    },
    {
        "id": "CS007",
        "source": "Lessons Vol I, Lesson 26",
        "birth": {
            "sex": "Male",
            "date": "Approximately 1965-1966",
            "time": "Morning (Aries lagna requires ~6:40-8:20 AM at AP latitude)",
            "place": "Andhra Pradesh, India",
            "calculation_note": (
                "This chart was INCORRECTLY attributed to April 4, 1970 (CS003). "
                "Lesson 26 discusses a DIFFERENT native with Aries lagna. Aries lagna "
                "cannot rise at 17:47 IST at AP latitudes (it rises 6:40-8:20 AM). "
                "PVR states: Venus=2nd lord in lagna(Aries), Jupiter=9th+12th lord in 3rd(Gemini) MKS, "
                "Saturn=10th+11th lord in 12th(Pisces). Jupiter in Gemini + Saturn in Pisces "
                "only overlaps in JUNE 1966 (verified via SWE). Birth is likely 1966 with Aries lagna "
                "in the morning. April 4, 1970 chart (CS003) has Virgo lagna at 17:47 IST "
                "— this is PVR's Narayana Dasha example, a different person entirely."
            ),
        },
        "events": [
            {
                "event": "Financial position analysis: wealth through D2 chart",
                "reasoning": [
                    "Venus is 2nd house lord in ASC (lagna) — shows good wealth when Venus dasa comes.",
                    "Jupiter is 9th and 12th lord in 3rd house in MKS (Marana Karaka Sthana). Planet in MKS = bad results for what it signifies. 9th house protection (fortune) is withdrawn.",
                    "Saturn is 10th and 11th lord in 12th house — normally bad, but Saturn is also Badhaka. 12th lord = expenses, losses. But Badhaka in 12th = financial anxieties will ease, relaxation, spending comfortably.",
                    "Saturn in 12th as Badhaka removes the obstacle (Badhaka) through 12th house dissolution — money flows more freely.",
                ],
            },
        ],
        "key_principles_from_case": [
            "Marana Karaka Sthana (MKS): Mercury in 7th, Sun in 12th, Moon in 8th, Venus in 6th, Mars in 7th, Jupiter in 3rd, Saturn in 1st, Rahu in 9th, Ketu in 5th — planet in MKS gives very bad results for its significations.",
            "Badhakasthana: for movable lagnas = 11th house; for fixed lagnas = 9th house; for dual lagnas = 7th house.",
            "Badhaka planet in 12th = the obstacle dissolves/goes away, bringing relief in that area of life.",
            "2nd lord in lagna (ASC) = wealth visible to self, good financial position in that planet's dasha.",
            "10th-11th lord in 12th = losses from career/income, but if that planet is Badhaka, it also removes blockages.",
        ],
    },
    {
        "id": "CS008",
        "source": "Lessons Vol I, Lesson 9",
        "birth": {
            "notes": "Chart used for planetary placement analysis",
        },
        "events": [
            {
                "event": "Gains through career and recognition",
                "dasha": "Jupiter Antardasha",
                "reasoning": [
                    "Jupiter in 3rd house from AL in Rasi (not ideal for gains from AL). Venus and Mercury in 6th house from AL.",
                    "In Antardasha of Jupiter: gains due to A11 (tangible profits) and recognition will come.",
                    "9th lord in 10th = very good for career — protects and blesses professional life.",
                    "Mercury (Me) has papakartari (surrounded by malefics on both sides) — career planet hemmed in.",
                ],
            },
        ],
        "key_principles_from_case": [
            "Planets in 3rd or 6th from AL = losses from that planet's significations (malefic effect from Arudha Lagna).",
            "Malefic in 3rd or 6th from AL = gains! (opposite of benefic rule). Benefic in 3rd or 6th from AL = loss.",
            "A11 = tangible profit and gains in that period.",
            "9th lord in 10th house = great blessings for career and professional reputation.",
            "Papakartari yoga: planet hemmed between malefics in adjacent houses = weakened, unable to fully deliver results.",
            "During the planet's own dasha, papakartari reduces the ability to deliver fully.",
        ],
    },
    {
        "id": "CS009",
        "source": "Lessons Vol II, Lessons 55-57 (Puzzle about Jan 14, 1980 incident)",
        "birth": {
            "notes": "Male chart — devastating event in native's life on Jan 14, 1980",
        },
        "events": [
            {
                "event": "Devastating personal event",
                "date": "January 14, 1980",
                "reasoning": [
                    "Analysis using Vimsottari Dasha + Narayana Dasha + Tithi Pravesha chart together.",
                    "All three systems must agree on the period for a major event to occur.",
                    "Tithi Pravesha chart (annual chart based on Sun returning to same longitude-tithi combo): gives the specific trigger within the year.",
                    "Mahadasha lord must have some connection to 8th house or its lord for devastating events.",
                    "The antardasha and pratyantardasha must also confirm the negative signification.",
                    "Check Arudha Lagna transits in the Tithi Pravesha chart — transits to/from 8th from AL show public setbacks.",
                ],
            },
        ],
        "key_principles_from_case": [
            "For major life events: Vimsottari Dasha + Narayana Dasha + Tithi Pravesha must ALL point to the same signification.",
            "8th house = sudden loss, transformation, hidden matters, death-like experiences, surgery.",
            "Tithi Pravesha chart: annual chart based on Sun returning to the same tithi-longitude combination as birth.",
            "In Tithi Pravesha, transits to/from 8th house from AL show major public setbacks.",
            "For devastation: mahadasha lord connected to 8th + antardasha lord connected to 8th + pratyantardasha triggering = three-level confirmation.",
        ],
    },
    {
        "id": "CS010",
        "source": "Lessons Vol II, Lessons 96-103 (Health and exchange dashas)",
        "birth": {
            "sex": "Female",
            "notes": "Running Moon Mahadasha",
        },
        "events": [
            {
                "event": "Strange/weird health problems",
                "dasha": "Moon-Moon Antardasha",
                "reasoning": [
                    "Moon is afflicted by the 8th lord Ketu. When Ketu or 8th lord is involved, problems are strange, weird, hard to detect.",
                    "Moon has an exchange with Mars — so from Mars antardasha onwards, Moon behaves like Mars.",
                    "In Moon-Moon dasha: Moon acts like itself, not Mars (exchange only applies from Mars antardasha).",
                    "For exchange results: they trigger in the SPECIFIC antardasha of the planet you exchange with.",
                    "Moon-Rahu will behave like Mars-Rahu (because of Moon-Mars exchange).",
                ],
            },
            {
                "event": "Paryaya Dasa of D6 analysis for illness",
                "reasoning": [
                    "D6 chart = chart for illnesses, litigations, worries.",
                    "Paryaya Dasa used in D6 when rasi lagna is in chara (movable) sign.",
                    "Running Scorpio dasa in D6 — Ketu is stronger lord (Scorpio has Mars and Ketu as co-lords).",
                    "For health, use D6 Paryaya Dasa. For the antardasha, use the sublord's placement in D6.",
                ],
            },
        ],
        "key_principles_from_case": [
            "Planetary exchange (Parivartana): exchange planets behave like each other, but ONLY in the specific antardasha of the exchange partner.",
            "Ketu or 8th lord involvement = problems are mysterious, hard to diagnose, strange in nature.",
            "D6 chart = illness, litigation, enemies, worries. Use Paryaya Dasa for D6.",
            "Chara lagna in D6 → J.Hora defaults to Chara Paryaya Dasa.",
            "Moon afflicted by 8th lord = emotional, health problems with hidden/mysterious quality.",
            "Check both the Moon sign and its nakshatra lord for health matters.",
        ],
    },
    {
        "id": "CS011",
        "source": "Integrated Approach, Various Chapters (Political chart: George W. Bush)",
        "birth": {
            "sex": "Male",
            "date": "July 6, 1946",
            "time": "7:26 AM (4:00 West of GMT)",
            "place": "New Haven, CT, USA (72W55, 41N18)",
        },
        "events": [
            {
                "event": "Jaya Yoga in D10 — electoral victory",
                "reasoning": [
                    "Jaya yoga in D10 (Dasamsa): when 10th house and its lord are strong, person wins important competitions.",
                    "Check D10 chart: during the dasha of a planet with Jaya yoga, political victory/career peak occurs.",
                    "In D-19 (Jupiter dasa at time of inauguration): Jupiter is in Marana Karaka Sthana (MKS) — showed no chance of win for second chart analyzed.",
                    "For elections: ATP chart (Annual Tithi Pravesha) shows the specific year's outcomes. Hora lord in D10 shows the nature of career events.",
                ],
            },
        ],
        "key_principles_from_case": [
            "Jaya Yoga in D10: strong 10th lord with good placement = wins competitions, rises to authority.",
            "Planet in MKS (Marana Karaka Sthana) in D10 Jupiter position = major career setback or loss of position.",
            "For political analysis: use D10 (Dasamsa) for career, D1 for overall, ATP chart for that specific year.",
            "ATP (Annual Tithi Pravesha) Hora lord = the ruling theme of that career year.",
            "Sun in D10: governs authority figures, bosses, government. Sun debilitated = bosses unhappy, instability.",
            "Saturn in D10: hard work, service-oriented career. With Sun = difficulty with authority figures.",
        ],
    },
    {
        "id": "CS012",
        "source": "Lessons Vol I, Lesson 41-42 (Marriage date rectification)",
        "birth": {
            "sex": "Male",
            "date": "January 20, 1968",
            "time": "2:55 AM IST",
            "place": "Bangalore, India",
        },
        "events": [
            {
                "event": "Marriage (exact date puzzle — one of four possible dates)",
                "reasoning": [
                    "Puzzle: four possible marriage dates given, must identify which is correct using chart.",
                    "Method: check which antardasha correlates with marriage significations (7th house, Venus, UL).",
                    "Ju Pratyantardasha: Jupiter has exchange with another planet — exchange planet activates in Jupiter's pratyantardasha.",
                    "Jupiter is 9th lord in good position from UL — gives marriage through its period.",
                    "Cp and Aq antardasha are good candidates — check which sign/lord connects to 7th house.",
                ],
            },
        ],
        "key_principles_from_case": [
            "Marriage puzzle resolution: test each possible date against dasha calculation — only one date will have the right MD/AD/PAD combination.",
            "For marriage timing: 7th lord, Venus (men), Jupiter (women), UL lord must connect to the active dasha.",
            "Exchange planet activates during the antardasha of the exchange partner (Parivartana rule).",
            "Parivartana (exchange) yoga: gives strong results but only in the mutual antardasha periods.",
            "For Cp antardasha: Saturn is 10th/11th lord showing career-related marriage or marriage to a working partner.",
        ],
    },
    {
        "id": "CS013",
        "source": "Integrated Approach, Part 1 Chapter",
        "birth": {
            "notes": "Composite chart — Scorpio lagna example",
        },
        "events": [
            {
                "event": "Aspect analysis — which planets aspect which houses/signs",
                "reasoning": [
                    "Sun in Cancer (9th house for Scorpio lagna): aspects Libra (12th), Capricorn (3rd from it), Cancer itself.",
                    "Moon in Leo (10th house): aspects Scorpio (1st/lagna), Aquarius (4th), Taurus (7th).",
                    "Mars in Capricorn (3rd house): aspects Cancer (9th), Aries (6th), Capricorn itself.",
                    "Mercury in Pisces (5th): aspects Virgo (11th), Gemini (8th), Pisces itself.",
                    "Jupiter in Sagittarius (2nd): aspects Gemini (8th), Pisces (5th), Sagittarius itself.",
                    "Venus in Taurus (7th): aspects Scorpio (1st), Leo (10th), Taurus itself.",
                    "Saturn in Capricorn (3rd): aspects Cancer (9th), Aries (6th), Capricorn itself.",
                    "Rahu in Libra (12th): aspects Capricorn (3rd), Aries (6th).",
                    "Ketu in Aries (6th): aspects Cancer (9th), Libra (12th).",
                ],
            },
        ],
        "key_principles_from_case": [
            "Each planet aspects its own sign + signs in special aspect patterns (full aspects).",
            "Mars/Saturn/Jupiter special aspects: Mars 4th/7th/8th; Saturn 3rd/7th/10th; Jupiter 5th/7th/9th from their position.",
            "Rahu/Ketu: aspect the 5th and 9th from their position (like Jupiter's trinal aspects).",
            "Argala: planets in 2nd, 4th, 5th, 11th from a house create intervention (argala) for that house.",
            "Virodhargala: planets in 12th, 10th, 9th, 3rd from a house obstruct the argala.",
            "For argala to work, the argala planet must be stronger than the virodhargala planet.",
        ],
    },
    {
        "id": "CS014",
        "source": "Lessons Vol I, Lessons 15-18 (Arudha Lagna and career)",
        "birth": {
            "notes": "Multiple charts discussed for AL analysis",
        },
        "events": [
            {
                "event": "Career significations and how AL shows public success",
                "reasoning": [
                    "AL (Arudha Lagna) = what the world sees about you, your social image, public reputation.",
                    "10th from AL = how you are perceived in your career by society.",
                    "Malefics in 3rd and 6th from AL = GAINS (upachaya positions strengthen malefic energy positively).",
                    "Benefics in 3rd and 6th from AL = LOSSES (benefics weaken when placed in dusthana from AL).",
                    "UL (Arudha of 12th) = tangible marriage, actual spouse's perception of you.",
                    "A7 (Arudha of 7th) = business partnerships visible to the world.",
                    "Planets in 11th from AL = income and gains from that planet's significations.",
                ],
            },
        ],
        "key_principles_from_case": [
            "AL rule: malefic in 3rd/6th from AL = gains. Benefic in 3rd/6th from AL = losses (reverse of dharma rule).",
            "10th from AL: career's public image. 7th from AL: business partnerships. 11th from AL: actual gains.",
            "UL = Arudha of 12th house: shows marriage as a tangible reality. Afflicted UL = troubled marriage visible publicly.",
            "A2 = resources and wealth visible publicly. A3 = visible initiative/enterprise.",
            "To find Arudha of a house: count same number of houses from the lord as the lord is from the house.",
            "If result falls in same house or 7th house: take the 10th from lord instead (special rule).",
        ],
    },
    {
        "id": "CS015",
        "source": "Lessons Vol II, Lesson 46 (Muhurtha example)",
        "birth": {
            "date": "May 13, 1997",
            "time": "12:01:30 PM",
            "place": "Andover, MA, USA (71W08)",
        },
        "events": [
            {
                "event": "Muhurtha analysis — auspicious timing",
                "reasoning": [
                    "Nakshatra at the time of the event is in Vayu tatwa — shows strength and utilization of forces.",
                    "Multiple planets in different directions pull in different directions — Nakshatra's vayu tatwa keeps them bound together.",
                    "For muhurtha: check lagna of the muhurtha chart, its lord, Moon's nakshatra, and the tithi.",
                    "Auspicious muhurtha: strong lagna lord, benefic in lagna or trine, Moon in good nakshatra, auspicious tithi (1, 2, 3, 5, 6, 7, 10, 11, 12).",
                ],
            },
        ],
        "key_principles_from_case": [
            "Muhurtha (electional astrology): choose the moment using lagna of that moment, not natal chart.",
            "For muhurtha: strong lagna lord + benefic in lagna/trine + good Moon nakshatra + auspicious tithi = success.",
            "Vayu tatwa nakshatras (Gemini, Libra, Aquarius group): shows intellect, communication, connection-making.",
            "Agni tatwa nakshatras: passion, leadership. Prithvi: stability. Jala: emotions, flow. Akasha: spirituality.",
            "Avoid muhurtha in natal 8th house period or when natal 8th lord is strongly active.",
        ],
    },
]


# ─────────────────────────────────────────────────────────────────────────────
# DASHA REASONING FRAMEWORK
# PVR's systematic methodology for analyzing WHY an event happened in a dasha
# ─────────────────────────────────────────────────────────────────────────────
DASHA_REASONING_FRAMEWORK = {
    "three_level_rule": {
        "description": "For any significant event, ALL three dasha levels must agree on the signification.",
        "levels": {
            "Mahadasha": "Sets the overall theme/domain of life in focus for 6-20 years",
            "Antardasha": "Specifies the sub-theme within the mahadasha — more specific event type",
            "Pratyantardasha": "The precise trigger — must directly indicate the specific event",
        },
        "pvr_quote": "Pratyantardasa has to be a perfect indicator of any event. Without PAD alignment, the event simply does not happen even if MD and AD point to it.",
    },
    "event_confirmation_checklist": [
        "1. Is the Mahadasha lord connected to the house governing the event domain?",
        "2. Does the Mahadasha lord have a relationship (aspect/conjunction/exchange) with that house lord?",
        "3. Is the Antardasha lord also connected to that house or its significations?",
        "4. Does the Pratyantardasha lord specifically indicate the event type?",
        "5. Are the significations of all three levels congruent — do they all point to the same story?",
        "6. Does the Tithi Pravesha (annual chart) for that year also show the event's theme?",
        "7. Does the transit of major planets (especially dasha lord) also support the timing?",
    ],
    "dasha_lord_analysis": {
        "description": "How to analyze a dasha lord's potential",
        "steps": [
            "What houses does the dasha lord own? (these domains come into focus)",
            "What house is the dasha lord placed in? (this modifies how and where results manifest)",
            "Is the dasha lord in dignity (own/exalted/friendly)? (strength of delivery)",
            "Is the dasha lord in MKS (Marana Karaka Sthana)? (gives very bad results)",
            "What planets aspect the dasha lord? (modifying influences)",
            "What is the dasha lord's nakshatra lord? (sub-theme from nakshatra lord's significations)",
            "Is the dasha lord a yogakaraka for this lagna? (auspicious results amplified)",
        ],
    },
    "period_entry_chart": {
        "description": "Dasa Pravesha Chakra (DPC) — chart cast for the exact moment the dasha begins",
        "usage": [
            "Cast chart for the exact date/time when the Mahadasha or Antardasha begins",
            "Use DPC ASC as lagna to assess the quality of that entire period",
            "The DPC lagna lord's strength shows how well the dasha delivers its promises",
            "Malefic influence on DPC lagna = difficult period overall",
            "Check the natal dasha lord's position in the DPC chart for additional clues",
        ],
    },
    "three_parts_rule": {
        "description": "Narayana Dasha / Chara Dasha timing within each Mahadasha",
        "rule": [
            "Divide each Mahadasha into three equal parts (slots)",
            "Part 1: Results of the SIGN itself (sirshodaya signs give results here; prishtodaya in Part 3)",
            "Part 2: Results of the SIGN LORD (lord's house placements, aspects, karaka)",
            "Part 3: Results of ASSOCIATIONS (planets occupying the sign in Rasi)",
            "For sirshodaya signs (Ge, Le, Vi, Li, Sc, Aq): peak results in Part 1",
            "For prishtodaya signs (Ar, Ta, Cn, Sg, Cp, Pi): peak results in Part 3",
        ],
        "sirshodaya": ["Gemini", "Leo", "Virgo", "Libra", "Scorpio", "Aquarius"],
        "prishtodaya": ["Aries", "Taurus", "Cancer", "Sagittarius", "Capricorn", "Pisces"],
        "ubhayodaya": ["Pisces"],
    },
    "exchange_parivartana_timing": {
        "description": "When do planetary exchanges (Parivartana yoga) deliver results?",
        "rule": "Exchange results manifest in the MUTUAL antardasha of the exchange partners",
        "examples": [
            "Moon-Mars exchange: In Moon MD, results of exchange appear in Mars AD (not Moon-Moon AD)",
            "The exchange makes Moon behave like Mars from Mars AD onwards in Moon MD",
            "Before Mars AD: Moon behaves as Moon itself",
            "After Mars AD: Moon behaves like Mars for rest of Moon MD",
        ],
    },
    "marana_karaka_sthana": {
        "description": "Planets in MKS (Marana Karaka Sthana) give very bad results for their significations",
        "planets": {
            "Mercury": "7th house",
            "Sun": "12th house",
            "Moon": "8th house",
            "Venus": "6th house",
            "Mars": "7th house",
            "Jupiter": "3rd house",
            "Saturn": "1st house (lagna)",
            "Rahu": "9th house",
            "Ketu": "5th house",
        },
    },
    "badhaka_rules": {
        "description": "Badhakasthana — the house of obstruction for each lagna type",
        "rules": {
            "Movable lagnas (Ar, Cn, Li, Cp)": "11th house is Badhakasthana",
            "Fixed lagnas (Ta, Le, Sc, Aq)": "9th house is Badhakasthana",
            "Dual lagnas (Ge, Vi, Sg, Pi)": "7th house is Badhakasthana",
        },
        "interpretation": [
            "Badhaka lord creates obstruction in health, career, or the area it occupies",
            "Badhaka planet in 12th house: the obstruction dissolves (goes away) — relief comes",
            "Badhaka with lagna lord: the native creates their own obstacles",
            "Badhaka in dasha: a period of significant challenges and blockages",
        ],
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# EVENT-INDICATOR PATTERNS (How PVR traces specific life events to chart factors)
# ─────────────────────────────────────────────────────────────────────────────
EVENT_INDICATOR_PATTERNS = {
    "career_job_loss": {
        "primary_houses": ["8th (sudden change)", "3rd (short break from career)"],
        "secondary_houses": ["10th (career)", "6th (service/employment)", "2nd (income)"],
        "planet_indicators": {
            "layoff/termination": "8th house or its lord active in dasha",
            "short_break": "3rd house or its lord active",
            "career_change": "8th lord + 10th lord dasha combination",
            "sudden_disruption": "Mars in 8th or aspecting 10th in dasha",
        },
        "pvr_principles": [
            "8th house = layoff, sudden change, instability in career",
            "3rd house = voluntary short break, change of pace",
            "Mars in 8th house = changes in career with sudden developments",
            "8th lord in 9th = instability related to foreign travel or dharma",
            "For career analysis always check D10 Dasamsa — Rasi chart shows the overall tendency",
        ],
    },
    "career_success": {
        "primary_houses": ["10th (career)", "11th (gains)", "6th (service)"],
        "planet_indicators": {
            "authority": "Planet in Indraamsa; 10th lord strong; Sun strong",
            "recognition": "5th house from AL activated; benefics on 10th",
            "income_gain": "11th lord dasha; A11 activated; malefic in 3rd/6th from AL",
            "foreign_career": "9th + 12th + 7th linked to 10th lord or dasha",
        },
        "pvr_principles": [
            "9th lord in 10th = great blessing for career",
            "Indraamsa = authority position; the ability to give full authority depends on the house placement",
            "Malefic in 3rd and 6th from AL = gains from career",
            "For stable career: dasha planet must have argala on 2nd, 6th, 10th houses (artha trikona)",
            "Saturn dasha for service-oriented career; Rahu for technology, foreign, unconventional",
        ],
    },
    "foreign_travel": {
        "primary_houses": ["9th (foreign travel)", "12th (foreign lands)", "3rd (short journeys)"],
        "planet_indicators": {
            "main_foreign_indicator": "9th lord or its occupants",
            "settlement_abroad": "12th lord + 9th lord combination",
            "temporary_travel": "3rd house or lord active",
            "immigration": "Rahu involvement + 9th + 12th",
        },
        "pvr_principles": [
            "9th house is MOST IMPORTANT for foreign travel — its lord is main planet to give result",
            "Check Paradesa Sahamam and Jalapatana Sahamam for foreign travel — their lords must link to active dashas",
            "Me as 9th and 12th lord in 7th = all three houses connected; irrespective of dasha, foreign travel indicated that year",
            "Rahu in dasha = foreign, unconventional, technology — strong indicator of foreign connection",
            "For foreign settlement: 12th, 4th (leaving home), 9th all connected to dasha",
        ],
    },
    "marriage": {
        "primary_houses": ["7th (marriage)", "UL (Arudha of 12th — tangible spouse)", "2nd (family)"],
        "secondary_houses": ["9th (fortune in marriage)", "5th (romance, attraction)"],
        "planet_indicators": {
            "men": "Venus as karaka; 7th lord; UL lord",
            "women": "Jupiter as karaka; 7th lord; UL lord",
            "timing": "Dasha of 7th lord or Venus (men) or Jupiter (women) + UL lord",
            "quality": "Check D9 Navamsa for spouse's nature and marriage quality",
        },
        "pvr_principles": [
            "Venus karaka for marriage in male charts; Jupiter karaka for female charts",
            "UL (Upapada Lagna = Arudha of 12th): shows the tangible marriage reality",
            "7th from UL: shows the quality of the spouse from society's perspective",
            "For marriage timing: 7th lord, Venus/Jupiter karaka, UL lord must all be linked to active dasha",
            "D9 Navamsa: primary chart for marriage quality, spouse's nature, longevity of marriage",
            "Venus afflicted by Mars in both Rasi AND D9 = marriage trouble confirmed",
            "Marriage timing: check Vivaha Sahamam (marriage sahama) — its lord must connect to dasha",
        ],
    },
    "divorce_separation": {
        "primary_houses": ["6th (conflicts)", "8th (transformation, 2nd from 7th = spouse's resources)", "12th (losses)"],
        "planet_indicators": {
            "fights": "Mars as 6th lord in D9 aspecting Venus",
            "separation": "Venus afflicted in both Rasi and D9",
            "legal_battle": "A6 in D9 activated (quarrels in marriage)",
            "court_cases": "A8 lord in D9 occupying A6",
        },
        "pvr_principles": [
            "Mars as 6th lord (lord of fights) in D9 aspecting/conjoining Venus = fights breaking marriage",
            "Venus afflicted in D9: check Mars, Saturn, Rahu aspects specifically",
            "A6 in D9 = quarrels and litigations specifically about marriage",
            "A8 lord in A6 in D9 = sudden risk of marriage breakdown leading to legal battles",
            "Mars in debilitation in D9 (Cancer) = strong but destructive martial energy",
            "Remedy for Mars problems in marriage: prayer to Kartikeya (Subrahmanya)",
        ],
    },
    "financial_gain": {
        "primary_houses": ["2nd (accumulated wealth)", "11th (income)", "5th (speculation, investments)"],
        "planet_indicators": {
            "wealth_influx": "11th lord + 2nd lord dasha; benefic in 2nd/11th",
            "property": "4th house + its lord active",
            "business_profit": "Malefic in 3rd or 6th from AL in dasha",
            "investment_gain": "5th lord + 11th lord connection",
        },
        "pvr_principles": [
            "D2 (Hora chart): use for all financial analysis. AL in D2 = overall financial image.",
            "A2 = actual bank balance. A11 = tangible profit. A8 = financial risk. UL = tangible loss.",
            "Exalted planet in D2 = money comes easily. Debilitated = work hard for money.",
            "Benefic in 3rd/6th from AL = financial loss. Malefic in 3rd/6th from AL = financial gains.",
            "For Dhana yoga: 2nd and 11th lords in mutual kendra/trikona = strong wealth combination",
        ],
    },
    "financial_loss": {
        "primary_houses": ["8th (sudden loss)", "12th (expenditure, losses)", "6th (loans, debts)"],
        "pvr_principles": [
            "12th house = losses, letting things go, expenditure",
            "8th house = sudden financial disruptions — up or down",
            "UL in D2 = tangible financial loss (visible financial setback)",
            "Badhaka in dasha = major financial blockage, loans, trouble",
            "Saturn (lord of loss through hard work) + 8th lord = sudden major loss",
        ],
    },
    "health_illness": {
        "primary_houses": ["6th (disease)", "8th (chronic illness)", "12th (hospitalization)"],
        "secondary_houses": ["1st (vitality)", "8th (surgery, hidden illness)"],
        "planet_indicators": {
            "acute_illness": "6th lord dasha; Mars involvement",
            "chronic_illness": "8th lord; Saturn involvement",
            "surgery": "Mars + 8th house connection in dasha",
            "mysterious_illness": "Ketu + 8th lord; 'strange and hard to detect'",
            "hospitalization": "12th house lord active; Venus 6th (hospitals)",
        },
        "pvr_principles": [
            "D6 chart = illness, litigations, enemies — use Paryaya Dasa for D6 analysis",
            "Ketu or 8th lord in Moon's dasha = mysterious, hard-to-diagnose health problems",
            "Mars in 8th = surgical events, accidents, sudden health events in its dasha",
            "Ketu in 5th (MKS for Ketu): problems with children, speculation; in 8th chart domain = chronic issues",
            "For health: check D6 (illness), D8 (longevity), D30 (misfortunes) divisional charts",
        ],
    },
    "death_of_relative": {
        "primary_houses": ["Karaka house for that relative + its 8th house = death of that relative"],
        "relatives": {
            "father": "9th house; 9th lord; Sun (karaka). Death = 4th from 9th = 12th house",
            "mother": "4th house; 4th lord; Moon (karaka). Death = 4th from 4th = 7th house",
            "spouse": "7th house. Death = 4th from 7th = 10th house",
            "children": "5th house. Death = 4th from 5th = 8th house",
            "siblings": "3rd house. Death = 4th from 3rd = 6th house",
        },
        "pvr_principles": [
            "For death of any relative: check their bhava lord + karaka in Rasi + D12 (Dvadasamsa for parents)",
            "3rd from any house = courage/longevity of that person's signification (opposite of 8th)",
            "8th from a house = death/transformation for what that house represents",
            "In D12: 1st house = father, 2nd house = mother specifically",
        ],
    },
    "spiritual_progress": {
        "primary_houses": ["12th (liberation, moksha)", "9th (dharma, guru)", "5th (past merits, mantra)"],
        "planet_indicators": {
            "spiritual_awakening": "Ketu + 12th lord; Jupiter trine; 9th lord strong",
            "guru_connection": "Jupiter + 9th house; 5th lord (mantra, teaching)",
            "foreign_spirituality": "Rahu + 9th + 12th",
            "renunciation": "Saturn + 12th + Ketu combination",
        },
        "pvr_principles": [
            "12th house = spiritual liberation, isolation, foreign lands, bed pleasures",
            "Ketu in 12th = strong indication of spiritual path, moksha orientation",
            "Jupiter in 9th or 12th = dharmic life, connection to teachers and sacred knowledge",
            "Sa + Ve + Ke = Tapaswi yoga — works hard, passionate but detached in approach",
            "Me aspecting Ke = talkative spiritual person; may be born to persons of unusual status",
            "9th lord strong = protected by fortune (bhagya) and connected to higher purpose",
        ],
    },
    "education": {
        "primary_houses": ["4th (basic education)", "9th (higher/special education)", "2nd (post-graduate)", "5th (intelligence)"],
        "secondary_houses": ["3rd, 4th, 6th, 11th = upachaya houses important for education"],
        "pvr_principles": [
            "D24 (Chaturvimshamsha) = chart for education. 4th = basic schooling, 9th = college/bachelor's, 2nd = post-grad.",
            "In D24: Skandamsa (planet exalted in amsa) = study of empowering/leadership subjects",
            "Mercury + Jupiter connection = academic brilliance, writing, teaching",
            "5th lord strong = intelligence, creativity, past life merit applied to education",
            "For educational success: D24 lagna lord strong, 4th lord connected to 9th or 5th",
        ],
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# LESSON-BY-LESSON KEY PRINCIPLES (from all 77 lessons)
# ─────────────────────────────────────────────────────────────────────────────
LESSON_KEY_PRINCIPLES = {
    "Lesson_1_5_foundations": [
        "Rasi chart is the primary chart; all divisional charts (vargas) are derived from it.",
        "Every planet has: Moolatrikona sign (most comfortable), own sign, exaltation, debilitation.",
        "Dig bala (directional strength): Jupiter/Mercury in 1st, Sun/Mars in 10th, Saturn in 7th, Moon/Venus in 4th.",
        "Natural benefics: Jupiter, Venus, Mercury (when alone), waxing Moon.",
        "Natural malefics: Saturn, Mars, Rahu, Ketu, waning Moon, Sun (slightly).",
        "Functional benefics/malefics: depends on lagna — yogakaraka planet is most auspicious.",
    ],
    "Lesson_6_10_house_significations": [
        "1st house (Lagna): self, body, personality, beginning of life, soul's purpose.",
        "2nd house: wealth, family, speech, food, eyes (right), accumulated assets.",
        "3rd house: siblings, courage, short journeys, communication, arts, hands.",
        "4th house: mother, home, property, vehicle, education (basic), happiness, heart.",
        "5th house: children, intellect, past life merit, speculation, romance, mantras.",
        "6th house: enemies, disease, service, debts, litigation, loans, maternal uncle.",
        "7th house: spouse, business partnerships, public dealings, travel, desires.",
        "8th house: longevity, sudden events, inheritance, occult, transformation, surgery.",
        "9th house: father, fortune, dharma, higher education, guru, religion, long journeys.",
        "10th house: career, fame, status, government, authority, actions in the world.",
        "11th house: gains, income, elder siblings, friends, fulfillment of desires.",
        "12th house: losses, expenses, liberation, foreign lands, isolation, bed pleasures.",
    ],
    "Lesson_11_15_special_lagnas": [
        "Arudha Lagna (AL): māyā — what the world sees about you. Material manifestation of self.",
        "Upapada Lagna (UL): tangible marriage. Afflictions to UL = visible marriage problems.",
        "Karakamsa: Atmakaraka's navamsa position determines spiritual path and special qualities.",
        "Ghati Lagna (GL): power and authority over others. Strong GL = powerful person.",
        "Hora Lagna (HL): wealth and material resources specifically.",
        "For Arudha padas: count same number of houses from lord as lord is from the house.",
        "If result falls in same house or 7th: take 10th from lord instead (correction rule).",
    ],
    "Lesson_16_20_special_dashas": [
        "Dwi-Saptati Sama Dasha (72 yrs): when 7th lord is in ASC or ASC lord is in 7th.",
        "Shasti Hayani Dasha (60 yrs): when Sun is in lagna at birth.",
        "Satabdika Dasha (100 yrs): when lagna is vargottama (same sign in D1 and D9).",
        "Shat-Trimsa Sama Dasha: daytime birth in Sun's hora OR nighttime in Moon's hora.",
        "Chaturaseethi Sama Dasha: when 10th lord is in 10th house — all 9 planets get equal periods.",
        "Shodasottari Dasha: lagna in Moon's hora in Krishna Paksha or Sun's hora in Shukla Paksha.",
        "Panchottari Dasha: rare — lagna in Cancer in both Rasi and Dvadasamsa — for long ventures.",
        "If multiple special dashas apply, use the one applicable to fewest people (most specific).",
        "Ruling planets of day (Hora chart): divide daytime into 8 equal parts starting with weekday lord.",
    ],
    "Lesson_21_25_timing_principles": [
        "Tithi (lunar day): shows quality of events. Pratipada (1st) to Amavasya (30th/new moon) cycle.",
        "Shubha tithis for marriage: 2, 3, 5, 6, 7, 10, 11, 12, 13.",
        "Ashtami (8th tithi) and Chaturdashi (14th) are generally inauspicious for beginnings.",
        "Hora lord: Lord of the hora (1/2 sign = 15°) — shows the specific energy of that moment.",
        "In ATP analysis: check hora lord's position in D10 for career events that year.",
        "Sahamas (sensitive points): Vivaha Sahama (marriage), Paradesa Sahama (foreign), Putra Sahama (children).",
        "Sahama lord's dasha = when that life area comes into focus.",
    ],
    "Lesson_26_30_narayana_dasha": [
        "Narayana Dasha is a Rasi/sign dasha — the sign itself becomes active for that period.",
        "Narayana shows your efforts; Lakshmi Dasha shows the blessings you receive.",
        "Period entry chart (Dasa Pravesha Chakra): cast chart for the moment dasha begins.",
        "Three-parts rule: sirshodaya = results in 1st part; prishtodaya = results in last part.",
        "Sirshodaya signs: Gemini, Leo, Virgo, Libra, Scorpio, Aquarius.",
        "Prishtodaya signs: Aries, Taurus, Cancer, Sagittarius, Capricorn, Pisces.",
        "Ubhayodaya (Pisces): gives results throughout all three parts.",
        "In D10 Narayana Dasha: 8th house bhoga in D10 = big career setback.",
        "Jaya yoga (10th lord strong in D10) = wins competitions in that dasha.",
        "Antardasha judgment: check bhoga house (where the sign's lord is placed) for sub-period events.",
    ],
    "Lesson_31_35_argala_virodhargala": [
        "Argala (intervention): planets in 2nd, 4th, 5th, 11th from a reference point create argala.",
        "Virodhargala (obstruction): planets in 12th, 10th, 9th, 3rd obstruct the argala.",
        "For argala to work: argala planet must be stronger than the opposing virodhargala planet.",
        "Argala from the 11th house is most powerful (gains, fulfillment).",
        "Argala from 2nd house: connects wealth and resources to that house's significations.",
        "Shubha (benefic) argala: benefic planets in argala positions = positive intervention.",
        "Papa (malefic) argala: malefic planets in argala positions = negative pressure/intervention.",
    ],
    "Lesson_36_40_prana_pada": [
        "Prana Pada Lagna (PPL): shows the basis of life-force for the native.",
        "When more planets are with the Mahadasha/Antardasha lord: the dasha gives results more broadly.",
        "Benefic planets with dasha lord = more auspicious results.",
        "Malefic planets with dasha lord = more challenging results.",
        "Hora lord at time of an event confirms the quality of that event.",
        "Indraamsa: planet in Indra's amsa gives authority — check which amsa each planet occupies.",
        "Yama amsa: routine, uninspiring work. Varuna amsa: dealing with people, patience.",
    ],
    "Lesson_41_45_divisional_charts": [
        "D1 (Rasi): overall life chart.",
        "D2 (Hora): wealth — use for all financial analysis.",
        "D3 (Drekkana): siblings, courage.",
        "D4 (Chaturthamsa): property, home, fortune from fixed assets.",
        "D6 (Shashthamsa): illness, enemies, litigation.",
        "D7 (Saptamsa): children, grandchildren.",
        "D9 (Navamsa): spouse, dharma, the hidden nature of planets.",
        "D10 (Dasamsa): career, professional life.",
        "D12 (Dvadasamsa): parents.",
        "D16 (Shodashamsa): vehicles, happiness.",
        "D20 (Vimshamsa): spiritual life, upasana.",
        "D24 (Chaturvimshamsha): education, learning.",
        "D27 (Nakshatramsa/Saptavimshamsha): strength/weakness of planets.",
        "D30 (Trimshamsha): misfortunes, sins, accidents.",
        "D40 (Khavedamsha): auspicious and inauspicious results.",
        "D45 (Akshavedamsha): general indications.",
        "D60 (Shashtyamsha): past life karma — most important divisional after D9.",
    ],
    "Lesson_46_50_muhurtha": [
        "Muhurtha (electional astrology): choose an auspicious moment for important activities.",
        "Key factors: lagna of muhurtha chart, Moon's nakshatra and tithi, lord of the weekday.",
        "Auspicious tithis: 2, 3, 5, 6, 7, 10, 11, 12.",
        "Avoid 8th (Ashtami), 14th (Chaturdashi), Amavasya (New Moon) for beginnings.",
        "Vayu tatwa nakshatras: Mrigashira, Chitra, Swati, Punarvasu, Vishakha, Shatabhisha — intellect, communication.",
        "Agni tatwa: passion, initiative, leadership — good for competitive ventures.",
        "For marriage muhurtha: Moon in good nakshatra + Venus strong + 7th lord strong in muhurtha chart.",
    ],
    "Lesson_51_60_advanced_prediction": [
        "For complex predictions: use Vimsottari Dasha + Narayana Dasha + Tithi Pravesha together.",
        "All three systems must agree for a major event to occur.",
        "Tithi Pravesha chart: annual chart; lagna changes each year based on Sun's tithi-longitude return.",
        "For health analysis: D6 (illness), D8 (longevity), D30 (misfortunes) together.",
        "Chara karakas (AK to GK) in Jaimini system: Atmakaraka shows soul's purpose.",
        "Atmakaraka in D9 = Karakamsa: determines spiritual orientation and highest achievements.",
        "For children analysis: D7 Saptamsa — lagna shows sex of 1st child (odd = boy, even = girl, except Cancer/Pisces).",
        "In D7: Sc and Sg are controversial lagnas — confirm using events (1st child's birth).",
        "Antardasha is more important than Mahadasha to see a SPECIFIC event.",
        "Mahadasha sets the domain; Antardasha narrows to the specific event type.",
    ],
    "Lesson_61_70_marriage_children": [
        "7th lord in ASC or ASC lord in 7th (mutual exchange/connection) = strong marriage yoga.",
        "UL (Upapada Lagna) affliction = troubled marriage. UL lord strong = good marriage.",
        "Jupiter karaka for spouse in female charts; Venus in male charts.",
        "Marriage timing: 7th lord + Venus/Jupiter karaka + UL lord must all connect to active dasha.",
        "For children: 5th house, 5th lord, Jupiter (karaka for children).",
        "D7 Saptamsa lagna type: Sagittarius = active, outgoing children; Scorpio = intense children.",
        "Barren planets (in Jyotish): Saturn, Mars, Mercury, Sun — can delay or restrict children.",
        "Fertile planets: Jupiter, Venus, Moon — give children when active with 5th house.",
        "Me + Sa conjoining Ketu = impotency or difficulty with children.",
        "Su + Ve aspecting Karakamsa = royal assignment, authority position.",
    ],
    "Lesson_71_77_advanced_topics": [
        "Chara dasha (Jaimini): active sign shows the domain of life being emphasized.",
        "Atmakaraka (AK): planet with highest degree — shows soul's purpose and karma.",
        "Amatyakaraka (AmK): helps AK in worldly matters — career, profession.",
        "Bhratrukaraka (BK): siblings and courage-related matters.",
        "Matrukaraka (MK): mother and emotional nourishment.",
        "Pitrukaraka (PK): father and fortune-related matters.",
        "Gnatikaraka (GK): competition, litigation, illness-related matters.",
        "Darakaraka (DK): spouse and partnerships.",
        "In Jaimini system: AK in D9 = Karakamsa lagna — most important for spiritual path.",
        "Special lagnas in Jaimini: Pada lagnas, Karakamsa, Svamsa — each shows different aspect of destiny.",
        "Naisargika (natural) karakas: Sun = soul, Mars = brothers, Saturn = servants/longevity.",
        "Sthira (fixed) karakas: mother = Moon (or Venus for some), father = Sun, etc.",
    ],
}


# ─────────────────────────────────────────────────────────────────────────────
# HOUSE OCCUPANT REASONING (from Main Textbook Chapter 1)
# PVR's explanations for specific planet-in-house combinations
# ─────────────────────────────────────────────────────────────────────────────
PLANET_IN_HOUSE_REASONING = {
    "Moon_in_ASC": "Gives new beginnings in Moon's dasha. Public-facing personality. New starts, fresh chapters.",
    "Moon_in_8th": "MKS for Moon — emotional turmoil, hidden health issues. 8th Moon = difficult emotional periods.",
    "Mars_in_7th": "MKS for Mars — difficulties in partnerships, aggressive spouse or conflicts in marriage.",
    "Mars_in_8th": "Changes in career with sudden developments. Layoffs, accidents, surgeries in Mars dasha.",
    "Jupiter_in_3rd": "MKS for Jupiter — 9th house protection withdrawn. Fortune and dharma weakened.",
    "Jupiter_in_9th": "Very powerful — blesses fortune, higher education, dharma. Excellent for prosperity.",
    "Saturn_in_1st": "MKS for Saturn — creates obstacles for the native's own personality and health.",
    "Saturn_in_12th": "If Saturn is also Badhaka: obstacles dissolve through 12th — financial ease eventually comes.",
    "Rahu_in_ASC": "Unconventional personality. Foreign connections, technology, research in Rahu's dasha.",
    "Rahu_in_9th": "MKS for Rahu — dharma undermined, father can be troubled. Foreign/unconventional dharma.",
    "Ketu_in_5th": "MKS for Ketu — trouble with children, speculation; deep spirituality possible.",
    "Ketu_in_12th": "Strong spiritual orientation. Liberation (moksha) indicated. Hidden foreign connections.",
    "Venus_in_6th": "MKS for Venus — relationship/marriage difficulties, health of spouse weakened.",
    "Mercury_in_7th": "MKS for Mercury — communication issues in partnerships. Business partners may deceive.",
    "Sun_in_12th": "MKS for Sun — father in foreign land or weak. Authority undermined. Spiritual orientation.",
    "8th_lord_in_9th": "Instability related to travel and fortune. Sudden disruptions in dharmic matters.",
    "6th_lord_in_12th": "Vipareeta Raja Yoga — reversal creates opportunity. Enemies eliminate themselves.",
    "9th_lord_in_10th": "Very powerful — fortune blesses career. Great professional reputation and success.",
    "10th_lord_in_12th": "Career may involve foreign lands, hospitals, ashrams, or hidden work.",
    "Moon_Mars_exchange": "From Mars antardasha in Moon MD: Moon behaves like Mars (passionate, energetic, hasty).",
}


# ─────────────────────────────────────────────────────────────────────────────
# SPECIAL YOGA REASONING (PVR's explanations for important yogas)
# ─────────────────────────────────────────────────────────────────────────────
SPECIAL_YOGA_REASONING = {
    "Vipareeta_Raja_Yoga": {
        "formation": "6th lord in 12th, 8th lord in 6th, 12th lord in 8th (or combinations)",
        "result": "Reversal of fortune — downfall of enemies, crises that turn into opportunities",
        "pvr": "6th lord in 12th = enemies eliminate themselves. The 6th house = enemies; 12th = their downfall.",
        "caveat": "Often brings difficulties THEN success — the reversal must complete first.",
    },
    "Gajakesari_Yoga": {
        "formation": "Moon conjunct or in kendra from Jupiter",
        "result": "Lasting fame, prosperity, good reputation",
        "pvr": "Moon with Jupiter gives Gajakesari — fame that lasts beyond the native's life. Wisdom and wealth.",
    },
    "Papakartari_Yoga": {
        "formation": "Planet hemmed between malefics in adjacent houses (12th and 2nd from the planet)",
        "result": "Planet unable to deliver full results — hemmed in, constrained",
        "pvr": "Mercury in papakartari: communication and career hemmed in, career struggles.",
    },
    "Marana_Karaka_Sthana": {
        "formation": "Specific house for each planet (Ju in 3rd, Sa in 1st, Sun in 12th, etc.)",
        "result": "Very bad results for what that planet signifies in its dasha",
        "pvr": "Jupiter in 3rd (MKS): 9th house protection withdrawn — fortune and dharma very weak in Jupiter dasha.",
    },
    "Exchange_Parivartana": {
        "formation": "Two planets in each other's signs",
        "result": "Strong yoga — planets cooperate, exchange energy, results manifest in mutual antardasha",
        "pvr": "Moon-Mars exchange: in Moon MD, from Mars AD onwards, Moon behaves exactly like Mars.",
    },
    "Jaya_Yoga": {
        "formation": "10th lord strong in D10 chart",
        "result": "Victory in competition, elections, career battles",
        "pvr": "Strong 10th lord in D10 = person wins when competing for positions, authority.",
    },
    "Tapaswi_Yoga": {
        "formation": "Saturn + Venus + Ketu conjunction",
        "result": "Person works hard, passionate but detached in their approach (ascetic quality)",
        "pvr": "Sa + Ve + Ke = Tapaswi. Even when deeply engaged, there is inner renunciation.",
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# MAIN INTERFACE FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def get_case_studies_for_domain(domain: str) -> list[dict]:
    """Return case studies relevant to a given life domain."""
    domain_lower = domain.lower()
    relevant = []
    for cs in CASE_STUDIES:
        for event in cs.get("events", []):
            event_text = (event.get("event", "") + " " + str(event.get("reasoning", ""))).lower()
            if any(kw in event_text for kw in domain_lower.split()):
                relevant.append(cs)
                break
    return relevant


def get_pvr_reasoning_for_event(event_type: str) -> dict:
    """Return PVR's reasoning patterns for a specific event type."""
    event_lower = event_type.lower()
    
    # Map event types to our pattern keys
    mapping = {
        "career": "career_success",
        "job": "career_job_loss",
        "layoff": "career_job_loss",
        "unemployed": "career_job_loss",
        "foreign": "foreign_travel",
        "abroad": "foreign_travel",
        "travel": "foreign_travel",
        "marriage": "marriage",
        "wedding": "marriage",
        "spouse": "marriage",
        "divorce": "divorce_separation",
        "separation": "divorce_separation",
        "financial": "financial_gain",
        "wealth": "financial_gain",
        "money": "financial_gain",
        "loss": "financial_loss",
        "debt": "financial_loss",
        "health": "health_illness",
        "illness": "health_illness",
        "disease": "health_illness",
        "surgery": "health_illness",
        "education": "education",
        "study": "education",
        "death": "death_of_relative",
        "spiritual": "spiritual_progress",
        "moksha": "spiritual_progress",
    }
    
    for kw, pattern_key in mapping.items():
        if kw in event_lower:
            return EVENT_INDICATOR_PATTERNS.get(pattern_key, {})
    
    return {}


def build_case_study_context(chart_data: dict, query_domain: str = "") -> str:
    """
    Build a context block from case studies that PVR analyzed — 
    including real examples with dasha reasoning for agents to use.
    """
    lines = []
    
    lines.append("## PVR Narasimha Rao's Case Study Reasoning Patterns")
    lines.append("")
    
    # Add dasha reasoning framework
    fw = DASHA_REASONING_FRAMEWORK
    lines.append("### Three-Level Dasha Rule (PVR's Core Method):")
    lines.append(fw["three_level_rule"]["description"])
    lines.append(f"PVR says: \"{fw['three_level_rule']['pvr_quote']}\"")
    lines.append("")
    lines.append("Event Confirmation Checklist:")
    for step in fw["event_confirmation_checklist"]:
        lines.append(f"  {step}")
    lines.append("")
    
    # Add MKS table
    lines.append("### Marana Karaka Sthana (MKS) — gives very bad results in dasha:")
    for planet, house in fw["marana_karaka_sthana"]["planets"].items():
        lines.append(f"  {planet}: {house}")
    lines.append("")
    
    # Add Badhaka rules
    badhaka = fw["badhaka_rules"]
    lines.append("### Badhaka (Obstruction) Houses by Lagna Type:")
    for lagna_type, house in badhaka["rules"].items():
        lines.append(f"  {lagna_type}: {house}")
    lines.append("")
    
    # Add relevant event patterns
    if query_domain:
        patterns = get_pvr_reasoning_for_event(query_domain)
        if patterns:
            lines.append(f"### PVR's Analysis Pattern for {query_domain.title()}:")
            for principle in patterns.get("pvr_principles", []):
                lines.append(f"  • {principle}")
            lines.append("")
    
    # Add 2-3 relevant case study summaries
    lagna = chart_data.get("lagna", "")
    active_dasha = chart_data.get("active_dasha", {})
    maha = active_dasha.get("maha_dasha", "")
    
    lines.append("### Relevant Real Chart Examples from PVR's Books:")
    
    # Show case studies with similar dasha or domain
    shown = 0
    for cs in CASE_STUDIES[:6]:
        for event in cs.get("events", []):
            event_dasha = event.get("dasha", "")
            if maha and maha in event_dasha:
                lines.append(f"\n**{cs['source']}** ({cs['birth'].get('date', 'unknown')})")
                lines.append(f"Event: {event['event']}")
                lines.append(f"Dasha: {event['dasha']}")
                lines.append("PVR's Reasoning:")
                for reason in event.get("reasoning", [])[:3]:
                    lines.append(f"  • {reason}")
                shown += 1
                break
        if shown >= 2:
            break
    
    if shown == 0:
        # Show first two case studies as general examples
        for cs in CASE_STUDIES[:2]:
            lines.append(f"\n**{cs['source']}** ({cs['birth'].get('date', 'unknown')})")
            if cs.get("events"):
                ev = cs["events"][0]
                lines.append(f"Event: {ev['event']}")
                lines.append(f"Dasha: {ev.get('dasha', 'unknown')}")
                for reason in ev.get("reasoning", [])[:2]:
                    lines.append(f"  • {reason}")
    
    # Add key universal principles
    lines.append("\n### Universal Principles from All 77 Lessons:")
    for principle in [
        "Pratyantardasha must PERFECTLY indicate the specific event — MD and AD alone are not enough.",
        "Malefic in 3rd/6th from AL = gains. Benefic in 3rd/6th from AL = losses (AL rule reversal).",
        "Parivartana (exchange) results activate only in the MUTUAL antardasha, not before.",
        "For major events: Vimsottari + Narayana Dasha + Tithi Pravesha must ALL agree.",
        "MKS planet in dasha = very bad results for what that planet signifies.",
        "8th house = transformation, sudden change, loss; 3rd house = short break, voluntary change.",
        "9th lord in 10th = great fortune blessing career. 6th lord in 12th = Vipareeta Raja Yoga.",
        "A planet in its own sign or exaltation in any divisional chart = strong results in that chart's domain.",
    ]:
        lines.append(f"  • {principle}")
    
    return "\n".join(lines)


def get_dasha_event_reasoning(maha_planet: str, antar_planet: str, event_type: str) -> str:
    """
    Generate PVR-style reasoning chain for why a specific dasha combination 
    might produce a specific event.
    """
    lines = []
    
    # Look for matching case studies
    for cs in CASE_STUDIES:
        for ev in cs.get("events", []):
            dasha_str = ev.get("dasha", "").lower()
            if maha_planet.lower() in dasha_str or antar_planet.lower() in dasha_str:
                lines.append(f"Similar case ({cs['source']}): {ev['event']}")
                lines.append(f"  Dasha: {ev['dasha']}")
                for r in ev.get("reasoning", [])[:2]:
                    lines.append(f"  • {r}")
                break
    
    # Add generic reasoning framework
    patterns = get_pvr_reasoning_for_event(event_type)
    if patterns:
        lines.append(f"\nKey indicators for {event_type} events:")
        for p in patterns.get("pvr_principles", [])[:4]:
            lines.append(f"  • {p}")
    
    return "\n".join(lines) if lines else ""
