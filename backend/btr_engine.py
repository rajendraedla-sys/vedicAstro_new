"""Birth Time Rectification Engine — Age-Aware Varga Triangulation."""

import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from enum import Enum

logger = logging.getLogger(__name__)


class AgeGroup(Enum):
    YOUTH = "youth"           # 15-24
    YOUNG_PROFESSIONAL = "young_professional"  # 25-35
    MATURE = "mature"         # 35+


@dataclass
class BTREvent:
    """A life event used for rectification."""
    event_type: str          # marriage, first_job, child_born, sibling, relocation, etc.
    varga: str              # D3, D7, D9, D10, D12, D24
    user_answer: dict       # Raw answer from user
    year: Optional[int] = None
    date_range: Optional[Tuple[str, str]] = None  # (start, end) ISO dates
    gender_detail: Optional[str] = None  # "male"/"female" for sibling/child
    weight: float = 1.0     # Memory reliability weight
    valid_time_window: Optional[Tuple[int, int]] = None  # (minute_offset_start, minute_offset_end) relative to stated time


@dataclass
class BTRResult:
    """Result of birth time rectification."""
    stated_time: str
    rectified_time: str
    shift_minutes: int
    confidence: float
    events_used: int
    events_satisfied: int
    events_dropped: List[str]
    transition_map: dict    # Which varga lagnas change at which minutes


class BTREngine:
    """Birth Time Rectification via age-aware varga triangulation."""

    SIGN_LIST = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
                 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']

    # Which vargas are relevant for each event type
    EVENT_VARGA_MAP = {
        "marriage": "D9",
        "relationship": "D9",
        "first_job": "D10",
        "career_peak": "D10",
        "promotion": "D10",
        "child_born": "D7",
        "sibling": "D3",
        "relocation": "D4",
        "parent_event": "D12",
        "education_change": "D24",
        "health_event": "D6",
        "property": "D4",
        "personality": "D1",
    }

    # Memory reliability weights by event type
    EVENT_WEIGHTS = {
        "child_born": 1.0,     # Exact date usually known
        "marriage": 0.95,      # Very reliable
        "first_job": 0.85,     # Year usually accurate
        "relocation": 0.80,    # Year usually accurate
        "sibling": 0.90,       # Gender is objective
        "career_peak": 0.70,   # Subjective
        "education_change": 0.75,
        "health_event": 0.70,
        "parent_event": 0.60,  # May not know exact year
        "personality": 0.50,   # Very subjective
        "relationship": 0.60,  # Subjective timing
        "property": 0.85,      # Usually documented
        "promotion": 0.70,
    }

    def __init__(self):
        self._chart_cache = {}

    def get_age_group(self, dob: str) -> AgeGroup:
        """Determine age cohort from DOB."""
        from datetime import date
        try:
            birth = datetime.strptime(dob, "%Y-%m-%d").date()
            age = (date.today() - birth).days // 365
        except Exception:
            age = 30  # Default

        if age < 25:
            return AgeGroup.YOUTH
        elif age < 35:
            return AgeGroup.YOUNG_PROFESSIONAL
        else:
            return AgeGroup.MATURE

    def get_probes_for_age(self, age_group: AgeGroup, chart_data: dict = None) -> List[dict]:
        """Return age-appropriate BTR probes.

        Includes research pre-check questions (verifiable predictions from the
        5-question framework) followed by varga-based probes for triangulation.
        """
        probes = []

        # Phase 1: Research pre-check (verifiable predictions from chart)
        if chart_data:
            research_probes = self._get_research_precheck_probes(chart_data, age_group)
            probes.extend(research_probes)

        # Phase 2: Age-specific varga probes
        if age_group == AgeGroup.YOUTH:
            probes = [
                {
                    "id": "sibling_gender",
                    "question": "Do you have an immediately younger sibling? If yes, are they male or female?",
                    "event_type": "sibling",
                    "varga": "D3",
                    "answer_type": "choice",
                    "options": ["No younger sibling", "Younger brother", "Younger sister"],
                    "why": "D3 (Drekkana) lagna determines sibling gender — odd sign = male, even sign = female",
                    "weight": 0.90,
                },
                {
                    "id": "education_change",
                    "question": "Did you change your field of study or face a sudden academic break? If yes, approximately what year?",
                    "event_type": "education_change",
                    "varga": "D24",
                    "answer_type": "year_optional",
                    "why": "D24 (Chaturvimshamsha) 8th/12th lord activation causes education disruptions",
                    "weight": 0.75,
                },
                {
                    "id": "parent_career",
                    "question": "Did your father or mother experience a major career shift or relocation? Around what year?",
                    "event_type": "parent_event",
                    "varga": "D12",
                    "answer_type": "year_optional",
                    "why": "D12 (Dwadashamsa) reflects parent karma and their major life transitions",
                    "weight": 0.60,
                },
                {
                    "id": "health_injury",
                    "question": "Did you have a notable physical injury, surgery, or bone fracture? Around what year?",
                    "event_type": "health_event",
                    "varga": "D6",
                    "answer_type": "year_optional",
                    "why": "D6 (Shashthamsa) Mars/Saturn dasha alignment with health events",
                    "weight": 0.70,
                },
            ]

        elif age_group == AgeGroup.YOUNG_PROFESSIONAL:
            probes = [
                {
                    "id": "first_job",
                    "question": "When did you secure your first major career role? What year was it?",
                    "event_type": "first_job",
                    "varga": "D10",
                    "answer_type": "year",
                    "why": "D10 (Dashamsa) lagna and 10th house activation during career entry",
                    "weight": 0.85,
                },
                {
                    "id": "relationship_milestone",
                    "question": "Was there a significant relationship milestone (engagement, marriage, meeting someone important, or a major breakup)? What year?",
                    "event_type": "relationship",
                    "varga": "D9",
                    "answer_type": "year_optional",
                    "why": "D9 (Navamsa) Venus/Jupiter activation during relationship events",
                    "weight": 0.60,
                },
                {
                    "id": "relocation",
                    "question": "Did you move to a new city or country? What year?",
                    "event_type": "relocation",
                    "varga": "D4",
                    "answer_type": "year_optional",
                    "why": "D4 (Chaturthamsa) 4th house lord activation during relocations",
                    "weight": 0.80,
                },
                {
                    "id": "education_end",
                    "question": "Did you change your field of study or face a sudden academic break around any year?",
                    "event_type": "education_change",
                    "varga": "D24",
                    "answer_type": "year_optional",
                    "why": "D24 education changes can narrow birth time",
                    "weight": 0.75,
                },
            ]

        else:  # MATURE
            probes = [
                {
                    "id": "first_child",
                    "question": "What is the gender of your first child? What year were they born?",
                    "event_type": "child_born",
                    "varga": "D7",
                    "answer_type": "gender_year",
                    "why": "D7 (Saptamsa) 5th house sign determines first child gender — odd sign = male, even sign = female",
                    "weight": 1.0,
                },
                {
                    "id": "marriage_year",
                    "question": "In what year did you get married (legal marriage)?",
                    "event_type": "marriage",
                    "varga": "D9",
                    "answer_type": "year",
                    "why": "D9 navamsa 7th lord dasha activation during marriage year",
                    "weight": 0.95,
                },
                {
                    "id": "career_peak",
                    "question": "In what year did you receive your most significant promotion or start your own business?",
                    "event_type": "career_peak",
                    "varga": "D10",
                    "answer_type": "year",
                    "why": "D10 10th house activation and yogakaraka dasha during career peak",
                    "weight": 0.70,
                },
                {
                    "id": "property_purchase",
                    "question": "Did you purchase a primary home or major property? What year?",
                    "event_type": "property",
                    "varga": "D4",
                    "answer_type": "year_optional",
                    "why": "D4 4th house lord period alignment with property acquisition",
                    "weight": 0.85,
                },
                {
                    "id": "sibling_check",
                    "question": "Do you have an immediately younger sibling? Male or female?",
                    "event_type": "sibling",
                    "varga": "D3",
                    "answer_type": "choice",
                    "options": ["No younger sibling", "Younger brother", "Younger sister"],
                    "why": "D3 lagna sign determines younger sibling gender",
                    "weight": 0.90,
                },
            ]

        return probes

    def _get_research_precheck_probes(self, chart_data: dict, age_group: AgeGroup) -> List[dict]:
        """Generate pre-check probes from the 5-question research framework.

        These are verifiable predictions the user can confirm/deny BEFORE
        we do the expensive chart sweep. If answers diverge, the birth time
        may be significantly off.
        """
        probes = []
        try:
            from vedic_research_engine import VedicResearchEngine
            engine = VedicResearchEngine(chart_data)
            precheck = engine.get_btr_precheck()

            # Foreign settlement pre-check (if relevant)
            if precheck.get('foreign_score', 0) >= 4:
                probes.append({
                    "id": "precheck_foreign",
                    "question": f"Your chart indicates {precheck['foreign_verdict'].lower()}. Have you lived abroad for extended periods?",
                    "event_type": "precheck",
                    "varga": "D4",
                    "answer_type": "choice",
                    "options": ["Yes, I live abroad", "Yes, lived abroad 2+ years", "Only short visits", "Never left home country"],
                    "why": f"Research framework foreign score: {precheck['foreign_score']}/14. Validates chart accuracy.",
                    "weight": 0.50,  # Lower weight — validation, not triangulation
                })

            # Direction pre-check
            if precheck.get('direction'):
                probes.append({
                    "id": "precheck_direction",
                    "question": f"If you relocated, was it towards the {precheck['direction']}? (e.g., from your birthplace)",
                    "event_type": "precheck",
                    "varga": "D1",
                    "answer_type": "choice",
                    "options": [f"Yes, {precheck['direction']}", "Different direction", "Haven't relocated", "Not sure"],
                    "why": f"Chart shows {precheck['direction']} as primary settlement direction.",
                    "weight": 0.40,
                })

            # Children pre-check (only for mature)
            if age_group == AgeGroup.MATURE and precheck.get('children_tendency'):
                probes.append({
                    "id": "precheck_children",
                    "question": f"Your chart suggests: {precheck['children_tendency']}. Does this match?",
                    "event_type": "precheck",
                    "varga": "D7",
                    "answer_type": "choice",
                    "options": ["Yes, matches exactly", "Partially correct", "No, opposite", "No children yet"],
                    "why": "Validates D7/H5 analysis before time rectification.",
                    "weight": 0.45,
                })

        except Exception as e:
            logger.warning(f"Research precheck failed: {e}")

        return probes

    def get_fallback_probe(self, skipped_probe_id: str, age_group: AgeGroup) -> Optional[dict]:
        """Adaptive probing (Gap #3 from BTRarch Run 6): when user can't answer
        a question (e.g., "I was adopted"), provide an alternative probe.
        """
        FALLBACKS = {
            # If user can't answer about parents → ask about health
            "parent_career": {
                "id": "fallback_health",
                "question": "Did you experience a major physical injury, surgery, or bone fracture? Around what year?",
                "event_type": "health_event",
                "varga": "D6",
                "answer_type": "year_optional",
                "why": "D6 (Shashthamsa) Mars/Saturn dasha alignment with health events — alternative to D12 parents",
                "weight": 0.70,
            },
            # If user can't answer about siblings → ask about personality
            "sibling_gender": {
                "id": "fallback_personality",
                "question": "Would you describe yourself as more analytical/communicative, or more emotional/intuitive?",
                "event_type": "personality",
                "varga": "D1",
                "answer_type": "choice",
                "options": ["Analytical, logical, data-driven", "Emotional, intuitive, nurturing",
                            "Leader, ambitious, commanding", "Balanced, artistic, philosophical"],
                "why": "D1 lagna type helps resolve cusp cases — alternative to D3 sibling check",
                "weight": 0.50,
            },
            # If user can't answer about education → ask about relocation
            "education_change": {
                "id": "fallback_relocation",
                "question": "Did you move to a new city or country? What year?",
                "event_type": "relocation",
                "varga": "D4",
                "answer_type": "year_optional",
                "why": "D4 (Chaturthamsa) 4th house lord activation during relocations",
                "weight": 0.80,
            },
            # If user can't answer about marriage → ask about relocation
            "relationship_milestone": {
                "id": "fallback_career",
                "question": "In what year did you receive your most significant promotion or career change?",
                "event_type": "career_peak",
                "varga": "D10",
                "answer_type": "year",
                "why": "D10 career milestones are well-documented and objective",
                "weight": 0.70,
            },
            # If user can't answer about children → ask about property
            "first_child": {
                "id": "fallback_property",
                "question": "Did you purchase a primary home or major property? What year?",
                "event_type": "property",
                "varga": "D4",
                "answer_type": "year_optional",
                "why": "D4 4th house lord period alignment with property acquisition",
                "weight": 0.85,
            },
        }

        return FALLBACKS.get(skipped_probe_id)

    def generate_chart_sweep(self, dob: str, tob: str, pob, ayanamsha: str = "Lahiri",
                              window_minutes: int = 15) -> List[dict]:
        """Generate charts at 1-minute intervals: T-window to T+window.

        Returns list of dicts with {minute_offset, tob, chart_data, varga_lagnas}.
        """
        from chart_service import compute_chart

        # Parse stated time
        parts = tob.split(":")
        base_hour = int(parts[0])
        base_min = int(parts[1]) if len(parts) > 1 else 0
        base_total_min = base_hour * 60 + base_min

        sweep = []
        for offset in range(-window_minutes, window_minutes + 1):
            total_min = base_total_min + offset
            if total_min < 0:
                total_min += 24 * 60
            elif total_min >= 24 * 60:
                total_min -= 24 * 60
            h = total_min // 60
            m = total_min % 60
            sweep_tob = f"{h:02d}:{m:02d}"

            try:
                # Compute chart for this time
                if isinstance(pob, dict):
                    result = compute_chart(dob=dob, tob=sweep_tob, pob=pob, ayanamsha=ayanamsha)
                else:
                    result = compute_chart(dob=dob, tob=sweep_tob, pob=str(pob), ayanamsha=ayanamsha)

                chart = result.get("chart_digest", result)

                # Extract varga lagnas
                varga_lagnas = self._extract_varga_lagnas(chart)

                sweep.append({
                    "minute_offset": offset,
                    "tob": sweep_tob,
                    "chart_data": chart,
                    "varga_lagnas": varga_lagnas,
                })
            except Exception as e:
                logger.warning(f"BTR sweep failed at offset {offset}: {e}")
                continue

        return sweep

    def _extract_varga_lagnas(self, chart: dict) -> dict:
        """Extract lagna signs for all divisional charts from chart data.

        For D1: direct from chart.lagna
        For D9, D10: computed from lagna longitude
        For D3, D4, D7, D12, D24: computed from lagna longitude
        """
        lagna_data = chart.get("planets", {}).get("Lagna", {})
        lagna_long = lagna_data.get("longitude", lagna_data.get("degree", 0))

        if not lagna_long or lagna_long == 0:
            # Try the top-level lagna
            return {"D1": chart.get("lagna", "Unknown")}

        sign_idx = int(lagna_long / 30) % 12
        deg_in_sign = lagna_long % 30

        lagnas = {}

        # D1 — Rasi
        lagnas["D1"] = self.SIGN_LIST[sign_idx]

        # D3 — Drekkana (each sign = 3 drekkanas of 10° each)
        d3_num = int(deg_in_sign / 10)
        # 1st drekkana = same sign, 2nd = 5th from sign, 3rd = 9th from sign
        d3_offsets = [0, 4, 8]
        lagnas["D3"] = self.SIGN_LIST[(sign_idx + d3_offsets[d3_num]) % 12]

        # D4 — Chaturthamsa (7.5° each)
        d4_num = int(deg_in_sign / 7.5)
        lagnas["D4"] = self.SIGN_LIST[(sign_idx + d4_num * 3) % 12]

        # D7 — Saptamsa (4.2857° each)
        d7_num = int(deg_in_sign / (30/7))
        if sign_idx % 2 == 0:  # Odd sign
            lagnas["D7"] = self.SIGN_LIST[(sign_idx + d7_num) % 12]
        else:  # Even sign
            lagnas["D7"] = self.SIGN_LIST[(sign_idx + 6 + d7_num) % 12]

        # D9 — Navamsa (3.333° each)
        d9_num = int(deg_in_sign / (30/9))
        element = sign_idx % 4  # 0=fire, 1=earth, 2=air, 3=water
        d9_start = [0, 9, 6, 3][element]
        lagnas["D9"] = self.SIGN_LIST[(d9_start + d9_num) % 12]

        # D10 — Dashamsa (3° each)
        d10_num = int(deg_in_sign / 3)
        if sign_idx % 2 == 0:  # Odd sign
            lagnas["D10"] = self.SIGN_LIST[(sign_idx + d10_num) % 12]
        else:  # Even sign
            lagnas["D10"] = self.SIGN_LIST[(sign_idx + d10_num + 9) % 12]

        # D12 — Dwadashamsa (2.5° each)
        d12_num = int(deg_in_sign / 2.5)
        lagnas["D12"] = self.SIGN_LIST[(sign_idx + d12_num) % 12]

        # D24 — Chaturvimshamsha (1.25° each, wraps 2x through zodiac)
        d24_num = int(deg_in_sign / 1.25)
        if sign_idx % 2 == 0:  # Odd sign: start from Leo (4)
            lagnas["D24"] = self.SIGN_LIST[(4 + d24_num) % 12]
        else:  # Even sign: start from Cancer (3)
            lagnas["D24"] = self.SIGN_LIST[(3 + d24_num) % 12]

        return lagnas

    def build_transition_map(self, sweep: List[dict]) -> dict:
        """Find at which minutes each varga lagna changes.

        Returns: {"D9": [{"minute": -3, "from": "Aries", "to": "Taurus"}, ...], ...}
        """
        transitions = {}
        vargas = ["D1", "D3", "D4", "D7", "D9", "D10", "D12", "D24"]

        for varga in vargas:
            transitions[varga] = []
            prev_lagna = None
            for entry in sweep:
                current_lagna = entry["varga_lagnas"].get(varga, "")
                if prev_lagna and current_lagna != prev_lagna:
                    transitions[varga].append({
                        "minute": entry["minute_offset"],
                        "from": prev_lagna,
                        "to": current_lagna,
                    })
                prev_lagna = current_lagna

        return transitions

    def map_event_to_constraint(self, event: BTREvent, sweep: List[dict],
                                 chart_data: dict) -> Optional[Tuple[int, int]]:
        """Map a user's life event answer to a valid time window (minutes).

        Returns (start_offset, end_offset) relative to stated time, or None if no constraint.
        """
        varga = event.varga

        if event.event_type == "sibling":
            # D3 lagna must be odd sign for brother, even for sister
            return self._constraint_sign_parity(sweep, "D3", event)

        elif event.event_type == "child_born":
            # D7 5th house sign parity determines child gender
            # Simplified: D7 lagna parity correlates with first child gender
            return self._constraint_sign_parity(sweep, "D7", event)

        elif event.event_type == "personality":
            # D1 lagna constraint from personality description
            return self._constraint_lagna_type(sweep, event)

        elif event.event_type in ("marriage", "first_job", "career_peak", "relocation",
                                    "education_change", "health_event", "parent_event",
                                    "relationship", "property", "promotion"):
            # Dasha-based constraint: the dasha lord active during the event year
            # must connect to the relevant varga house
            return self._constraint_dasha_varga(sweep, event, chart_data)

        return None

    def _constraint_sign_parity(self, sweep: List[dict], varga: str,
                                  event: BTREvent) -> Optional[Tuple[int, int]]:
        """Find time window where varga lagna has correct sign parity (odd/even)."""
        answer = event.user_answer

        # Determine desired parity
        want_odd = None
        if event.event_type == "sibling":
            choice = answer.get("choice", "")
            if "brother" in choice.lower():
                want_odd = True   # Odd sign = male
            elif "sister" in choice.lower():
                want_odd = False  # Even sign = female
            else:
                return None  # No sibling — no constraint

        elif event.event_type == "child_born":
            gender = answer.get("gender", "")
            if gender.lower() == "male":
                want_odd = True
            elif gender.lower() == "female":
                want_odd = False
            else:
                return None

        if want_odd is None:
            return None

        # Find contiguous ranges where lagna sign parity matches
        valid_minutes = []
        for entry in sweep:
            lagna = entry["varga_lagnas"].get(varga, "")
            if not lagna:
                continue
            idx = self.SIGN_LIST.index(lagna) if lagna in self.SIGN_LIST else -1
            if idx < 0:
                continue
            is_odd = (idx % 2 == 0)  # Aries=0=odd, Taurus=1=even, etc.
            if is_odd == want_odd:
                valid_minutes.append(entry["minute_offset"])

        if not valid_minutes:
            return None
        return (min(valid_minutes), max(valid_minutes))

    def _constraint_lagna_type(self, sweep: List[dict],
                                event: BTREvent) -> Optional[Tuple[int, int]]:
        """Constraint from personality/lagna type matching."""
        # This is the cusp-case scenario — user describes their personality
        # and we match to compatible lagnas
        answer = event.user_answer
        traits = answer.get("traits", "")

        # Simple mapping of trait keywords to lagna types
        ANALYTICAL_SIGNS = {"Gemini", "Virgo"}
        EMOTIONAL_SIGNS = {"Cancer", "Pisces", "Scorpio"}
        LEADERSHIP_SIGNS = {"Aries", "Leo", "Capricorn"}
        BALANCED_SIGNS = {"Libra", "Taurus", "Aquarius", "Sagittarius"}

        target_signs = set()
        if any(w in traits.lower() for w in ["analytical", "logical", "data", "detail", "communicat"]):
            target_signs |= ANALYTICAL_SIGNS
        if any(w in traits.lower() for w in ["emotional", "intuitive", "nurturing", "home"]):
            target_signs |= EMOTIONAL_SIGNS
        if any(w in traits.lower() for w in ["leader", "ambitious", "authorit", "command"]):
            target_signs |= LEADERSHIP_SIGNS
        if any(w in traits.lower() for w in ["balanced", "artistic", "stable", "philosophical"]):
            target_signs |= BALANCED_SIGNS

        if not target_signs:
            return None

        valid_minutes = []
        for entry in sweep:
            lagna = entry["varga_lagnas"].get("D1", "")
            if lagna in target_signs:
                valid_minutes.append(entry["minute_offset"])

        if not valid_minutes:
            return None
        return (min(valid_minutes), max(valid_minutes))

    def _constraint_dasha_varga(self, sweep: List[dict], event: BTREvent,
                                  chart_data: dict) -> Optional[Tuple[int, int]]:
        """Constraint from dasha-varga alignment for timing events.

        For each sweep entry, check if the varga lagna puts the event-relevant
        house lord in a favorable position. Different vargas matter for different events:
        - marriage → D9 lagna should make 7th lord well-placed
        - career → D10 lagna should make 10th lord well-placed
        - relocation → D4 lagna should make 4th lord in 9/12
        """
        year = event.user_answer.get("year")
        if not year:
            return None

        varga = event.varga
        SIGN_LIST = self.SIGN_LIST

        # Determine which house matters in the varga
        VARGA_EVENT_HOUSE = {
            "D9": 7,    # Marriage: 7th from D9 lagna
            "D10": 10,  # Career: 10th from D10 lagna
            "D4": 4,    # Relocation: 4th lord in movable position
            "D7": 5,    # Children: 5th from D7 lagna
            "D24": 5,   # Education: 5th from D24
            "D12": 9,   # Parents: 9th (father) from D12
            "D6": 6,    # Health: 6th from D6
        }
        target_house = VARGA_EVENT_HOUSE.get(varga, 1)

        # For timing events: we prefer varga lagnas where the target house
        # falls in a sign ruled by a benefic or the dasha lord active in the event year.
        # Since exact dasha-per-sweep is expensive, use a structural heuristic:
        # Score each sweep entry by how "favorable" the varga lagna is for this event.

        scored = []
        for entry in sweep:
            varga_lagna = entry["varga_lagnas"].get(varga, "")
            if not varga_lagna or varga_lagna not in SIGN_LIST:
                continue

            v_idx = SIGN_LIST.index(varga_lagna)
            target_sign = SIGN_LIST[(v_idx + target_house - 1) % 12]
            target_lord = self._sign_lord(target_sign)

            # Score: prefer when target lord is naturally strong
            # (kendra/trikona placement from varga lagna)
            target_lord_house = 0
            chart = entry.get("chart_data", chart_data)
            if chart and chart.get("planets", {}).get(target_lord, {}).get("house"):
                target_lord_house = int(chart["planets"][target_lord].get("house", 0))

            score = 0
            if target_lord_house in [1, 4, 5, 7, 9, 10]:
                score = 2  # Kendra/trikona
            elif target_lord_house in [2, 11]:
                score = 1  # Supportive
            elif target_lord_house in [6, 8, 12]:
                score = -1  # Dusthana

            scored.append((entry["minute_offset"], score))

        if not scored:
            return None

        # Apply Gaussian blur for date uncertainty (Gap #6 from BTRarch)
        # Recent events: tight window. Childhood: wide window.
        # Here we select all minutes with score >= median score
        scores = [s for _, s in scored]
        if not scores:
            return None
        median = sorted(scores)[len(scores) // 2]
        valid_minutes = [m for m, s in scored if s >= median]

        if not valid_minutes:
            valid_minutes = [m for m, _ in scored]

        return (min(valid_minutes), max(valid_minutes))

    @staticmethod
    def _sign_lord(sign: str) -> str:
        """Get sign lord."""
        LORDS = {
            "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
            "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
            "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
            "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
        }
        return LORDS.get(sign, "Sun")

    def triangulate(self, events: List[BTREvent], sweep: List[dict],
                     chart_data: dict) -> BTRResult:
        """Find the birth time that satisfies the maximum number of event constraints.

        Algorithm:
        1. Map each event to a valid time window
        2. Find the intersection of all windows
        3. If empty intersection, drop lowest-weight event and retry
        4. Return the center of the intersection as rectified time
        """
        stated_tob = sweep[len(sweep)//2]["tob"] if sweep else "12:00"

        # Step 1: Map events to time windows
        windowed_events = []
        for event in events:
            window = self.map_event_to_constraint(event, sweep, chart_data)
            if window:
                event.valid_time_window = window
                windowed_events.append(event)

        if not windowed_events:
            return BTRResult(
                stated_time=stated_tob,
                rectified_time=stated_tob,
                shift_minutes=0,
                confidence=0.0,
                events_used=0,
                events_satisfied=0,
                events_dropped=[e.event_type for e in events],
                transition_map={},
            )

        # Step 2: Intersect all windows
        dropped = []
        remaining = sorted(windowed_events, key=lambda e: e.weight, reverse=True)

        intersection = self._intersect_windows(remaining)

        # Step 3: If empty, drop lowest-weight event and retry
        while intersection is None and len(remaining) > 1:
            dropped_event = remaining.pop()  # Lowest weight (list is sorted desc)
            dropped.append(dropped_event.event_type)
            intersection = self._intersect_windows(remaining)

        if intersection is None:
            # Even single event failed
            return BTRResult(
                stated_time=stated_tob,
                rectified_time=stated_tob,
                shift_minutes=0,
                confidence=0.1,
                events_used=len(events),
                events_satisfied=0,
                events_dropped=[e.event_type for e in events],
                transition_map=self.build_transition_map(sweep),
            )

        # Step 4: Center of intersection = rectified time
        center_offset = (intersection[0] + intersection[1]) // 2

        # Find the sweep entry closest to center
        best_entry = min(sweep, key=lambda s: abs(s["minute_offset"] - center_offset))
        rectified_tob = best_entry["tob"]

        # Confidence = events_satisfied / events_total * spread_factor
        events_satisfied = len(remaining)
        spread = intersection[1] - intersection[0]
        spread_factor = max(0.5, 1.0 - spread / 30)  # Narrower = more confident
        confidence = (events_satisfied / len(events)) * spread_factor
        confidence = round(min(1.0, confidence), 2)

        return BTRResult(
            stated_time=stated_tob,
            rectified_time=rectified_tob,
            shift_minutes=center_offset,
            confidence=confidence,
            events_used=len(events),
            events_satisfied=events_satisfied,
            events_dropped=dropped,
            transition_map=self.build_transition_map(sweep),
        )

    def _intersect_windows(self, events: List[BTREvent]) -> Optional[Tuple[int, int]]:
        """Intersect all event time windows. Returns None if empty."""
        if not events:
            return None

        lo = -999
        hi = 999
        for e in events:
            if e.valid_time_window:
                lo = max(lo, e.valid_time_window[0])
                hi = min(hi, e.valid_time_window[1])

        if lo > hi:
            return None
        return (lo, hi)

    # ══════════════════════════════════════════════════════════════════════
    # DEFERRED #5: Coarse-to-Fine Two-Pass Sweep (BTRarch Run 10)
    # ══════════════════════════════════════════════════════════════════════

    def generate_coarse_fine_sweep(self, dob: str, tob: str, pob,
                                    ayanamsha: str = "Lahiri",
                                    coarse_window: int = 30,
                                    coarse_step: int = 5) -> dict:
        """Two-phase sweep for uncertain birth times (e.g., "between 2-3 PM").

        Phase 1 (Coarse): ±30 min at 5-min intervals → 13 charts
        Phase 2 (Fine): ±5 min around best coarse window at 1-min intervals → 11 charts

        Returns: {coarse_sweep, coarse_transition_map, fine_sweep, fine_transition_map,
                  narrowed_window}
        """
        from chart_service import compute_chart

        # Parse base time
        parts = tob.split(":")
        base_hour = int(parts[0])
        base_min = int(parts[1]) if len(parts) > 1 else 0
        base_total_min = base_hour * 60 + base_min

        # Phase 1: Coarse sweep
        coarse_sweep = []
        for offset in range(-coarse_window, coarse_window + 1, coarse_step):
            total_min = (base_total_min + offset) % (24 * 60)
            h, m = total_min // 60, total_min % 60
            sweep_tob = f"{h:02d}:{m:02d}"
            try:
                if isinstance(pob, dict):
                    result = compute_chart(dob=dob, tob=sweep_tob, pob=pob, ayanamsha=ayanamsha)
                else:
                    result = compute_chart(dob=dob, tob=sweep_tob, pob=str(pob), ayanamsha=ayanamsha)
                chart = result.get("chart_digest", result)
                coarse_sweep.append({
                    "minute_offset": offset,
                    "tob": sweep_tob,
                    "chart_data": chart,
                    "varga_lagnas": self._extract_varga_lagnas(chart),
                })
            except Exception as e:
                logger.warning(f"Coarse sweep failed at {offset}: {e}")

        coarse_transitions = self.build_transition_map(coarse_sweep)

        # Identify transition-rich zone (where most varga lagnas change)
        transition_minutes = set()
        for varga, changes in coarse_transitions.items():
            for ch in changes:
                transition_minutes.add(ch["minute"])

        # Narrow to ±5 min around the densest transition zone
        if transition_minutes:
            center = sorted(transition_minutes)[len(transition_minutes) // 2]
        else:
            center = 0  # No transitions found, fine-tune around stated time

        # Phase 2: Fine sweep around center
        fine_window = 5
        fine_sweep = []
        for offset in range(center - fine_window, center + fine_window + 1):
            total_min = (base_total_min + offset) % (24 * 60)
            h, m = total_min // 60, total_min % 60
            sweep_tob = f"{h:02d}:{m:02d}"
            try:
                if isinstance(pob, dict):
                    result = compute_chart(dob=dob, tob=sweep_tob, pob=pob, ayanamsha=ayanamsha)
                else:
                    result = compute_chart(dob=dob, tob=sweep_tob, pob=str(pob), ayanamsha=ayanamsha)
                chart = result.get("chart_digest", result)
                fine_sweep.append({
                    "minute_offset": offset,
                    "tob": sweep_tob,
                    "chart_data": chart,
                    "varga_lagnas": self._extract_varga_lagnas(chart),
                })
            except Exception as e:
                logger.warning(f"Fine sweep failed at {offset}: {e}")

        fine_transitions = self.build_transition_map(fine_sweep)

        return {
            "coarse_sweep": coarse_sweep,
            "coarse_transition_map": coarse_transitions,
            "fine_sweep": fine_sweep,
            "fine_transition_map": fine_transitions,
            "narrowed_center": center,
            "narrowed_window": (center - fine_window, center + fine_window),
        }

    # ══════════════════════════════════════════════════════════════════════
    # DEFERRED #2: LLM Re-Probing on Conflict (BTRarch Run 5)
    # ══════════════════════════════════════════════════════════════════════

    def generate_conflict_clarification(self, dropped_events: List[BTREvent],
                                         remaining_events: List[BTREvent]) -> List[dict]:
        """When events conflict (empty intersection), generate LLM clarification
        questions for each dropped event.

        Example: User said "married 2015" but chart shows 2017 alignment.
        LLM asks: "Was 2015 your legal marriage, or when you moved in together?"
        """
        clarifications = []
        for event in dropped_events:
            clarification = self._build_clarification(event)
            if clarification:
                clarifications.append(clarification)
        return clarifications

    def _build_clarification(self, event: BTREvent) -> Optional[dict]:
        """Build a specific clarification question for a dropped event."""
        year = event.user_answer.get("year", "")
        choice = event.user_answer.get("choice", "")

        CLARIFICATION_TEMPLATES = {
            "marriage": {
                "question": f"You mentioned marriage around {year}. Was that the legal/official marriage, "
                            f"or when you first met/moved in together? The exact legal date matters for chart alignment.",
                "options": [
                    f"Legal marriage was in {year}",
                    f"Legal marriage was 1-2 years later",
                    f"Legal marriage was 1-2 years earlier",
                    f"It was when we met/moved in, legal marriage was different",
                ],
                "retry_field": "year",
            },
            "first_job": {
                "question": f"You mentioned first career role in {year}. Was that when you started working, "
                            f"or when you got your first 'real' job (not internship/part-time)?",
                "options": [
                    f"Started working in {year}",
                    f"That was an internship, real job was later",
                    f"The year might be off by 1-2 years",
                ],
                "retry_field": "year",
            },
            "relocation": {
                "question": f"You mentioned relocating around {year}. Was that when you physically moved, "
                            f"or when you decided to move? Did you move in phases?",
                "options": [
                    f"Physically moved in {year}",
                    f"Decided in {year}, moved 6-12 months later",
                    f"The year might be off",
                ],
                "retry_field": "year",
            },
            "child_born": {
                "question": "Let me double-check: is the gender of your first biological child correct, "
                            "or were there earlier pregnancies/losses that might change the sequence?",
                "options": [
                    "First child info is correct",
                    "There was an earlier pregnancy/loss",
                    "The gender might be wrong — I have both",
                ],
                "retry_field": "gender",
            },
            "sibling": {
                "question": "About your younger sibling: are they your immediate next sibling, "
                            "or are there step-siblings/half-siblings in between?",
                "options": [
                    "Immediate next sibling, info is correct",
                    "There are step/half siblings I didn't count",
                    "I'm actually not sure of the order",
                ],
                "retry_field": "choice",
            },
        }

        template = CLARIFICATION_TEMPLATES.get(event.event_type)
        if not template:
            return None

        return {
            "event_type": event.event_type,
            "original_answer": event.user_answer,
            "clarification": template["question"],
            "options": template["options"],
            "retry_field": template["retry_field"],
        }

    def triangulate_with_clarification(self, events: List[BTREvent], sweep: List[dict],
                                        chart_data: dict) -> dict:
        """Enhanced triangulation that returns conflict clarifications instead of
        silently dropping events.

        Returns: {result: BTRResult, conflicts: List[clarification], needs_clarification: bool}
        """
        result = self.triangulate(events, sweep, chart_data)

        # If events were dropped, generate clarification questions
        conflicts = []
        if result.events_dropped:
            dropped_event_objects = [e for e in events if e.event_type in result.events_dropped]
            remaining_event_objects = [e for e in events if e.event_type not in result.events_dropped]
            conflicts = self.generate_conflict_clarification(dropped_event_objects, remaining_event_objects)

        return {
            "result": result,
            "conflicts": conflicts,
            "needs_clarification": len(conflicts) > 0,
        }

    # ══════════════════════════════════════════════════════════════════════
    # DEFERRED #9: Post-Rectification Recomputation
    # ══════════════════════════════════════════════════════════════════════

    def recompute_chart_with_rectified_time(self, dob: str, rectified_tob: str,
                                              pob, ayanamsha: str = "Lahiri") -> dict:
        """Recompute the full chart with the rectified birth time.

        This invalidates the old chart and produces a new one with corrected
        divisional charts, dasha periods, and feature vectors.
        """
        from chart_service import compute_chart

        try:
            if isinstance(pob, dict):
                result = compute_chart(dob=dob, tob=rectified_tob, pob=pob, ayanamsha=ayanamsha)
            else:
                result = compute_chart(dob=dob, tob=rectified_tob, pob=str(pob), ayanamsha=ayanamsha)

            chart = result.get("chart_digest", result)

            return {
                "success": True,
                "chart_digest": chart,
                "rectified_tob": rectified_tob,
                "varga_lagnas": self._extract_varga_lagnas(chart),
            }
        except Exception as e:
            logger.error(f"Recomputation failed: {e}")
            return {"success": False, "error": str(e)}


# Singleton
_btr_engine = None

def get_btr_engine() -> BTREngine:
    global _btr_engine
    if _btr_engine is None:
        _btr_engine = BTREngine()
    return _btr_engine
