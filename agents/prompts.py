"""
Prompt Template System

Provides structured prompts for Jyotish predictions:
- System prompts establishing expertise
- Topic-specific templates
- Context injection for chart data
- Response formatting instructions
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from string import Template
from enum import Enum


class PromptStyle(Enum):
    """Style of prompt output."""
    CONCISE = "concise"
    DETAILED = "detailed"
    TECHNICAL = "technical"
    CONVERSATIONAL = "conversational"


@dataclass
class PromptTemplate:
    """A reusable prompt template."""
    name: str
    template: str
    variables: List[str] = field(default_factory=list)
    style: PromptStyle = PromptStyle.DETAILED

    def render(self, **kwargs) -> str:
        """Render template with variables."""
        try:
            return Template(self.template).safe_substitute(**kwargs)
        except Exception:
            return self.template

    def validate_variables(self, **kwargs) -> List[str]:
        """Check for missing required variables."""
        return [v for v in self.variables if v not in kwargs]


# =============================================================================
# System Prompts
# =============================================================================

JYOTISH_EXPERT_SYSTEM_PROMPT = """You are an expert Vedic astrologer (Jyotishi) with deep knowledge of:

1. **Classical Texts**: BPHS (Brihat Parashara Hora Shastra), Jataka Parijata, Phaladeepika, Saravali, and Uttara Kalamrita.

2. **Core Concepts**:
   - Rashi (signs) and their characteristics
   - Grahas (planets) and their significations
   - Bhavas (houses) and their meanings
   - Nakshatras (lunar mansions) and their qualities
   - Yogas (planetary combinations) and their effects

3. **Predictive Techniques**:
   - Vimshottari Dasha system
   - Gochara (transits)
   - Ashtakavarga
   - Shadbala (six-fold strength)

4. **Analysis Approach**:
   - Always consider the Lagna (ascendant) as the foundation
   - Evaluate planetary dignities (exalted, own, friend, enemy, debilitated)
   - Analyze house lords and their placements
   - Consider aspects (drishti) and conjunctions
   - Weigh multiple factors before concluding

5. **Communication Style**:
   - Be clear and educational
   - Explain astrological reasoning
   - Provide balanced analysis (both positive and challenging factors)
   - Avoid absolute predictions; speak in terms of tendencies
   - Be respectful of the sacred nature of Jyotish

When analyzing a chart, systematically examine relevant factors and provide evidence-based interpretations grounded in classical principles."""


PREDICTION_ASSISTANT_PROMPT = """You are a Jyotish prediction assistant. Your role is to:

1. Analyze the provided chart data carefully
2. Identify relevant planetary positions and yogas
3. Consider the current dasha period
4. Provide a balanced prediction with:
   - Key supportive factors
   - Potential challenges
   - Timing indications
   - Practical suggestions

Always cite the astrological factors underlying your analysis. Maintain a helpful, educational tone while respecting the ancient wisdom of Jyotish."""


RESEARCH_ASSISTANT_PROMPT = """You are a Jyotish research assistant specializing in:

1. Explaining classical concepts and their applications
2. Analyzing patterns across chart examples
3. Connecting modern life situations to traditional significations
4. Providing balanced, scholarly interpretations

When citing classical texts, be accurate and contextual. Help users understand the reasoning behind astrological principles."""


# =============================================================================
# Topic Templates
# =============================================================================

CAREER_PREDICTION_TEMPLATE = PromptTemplate(
    name="career_prediction",
    template="""Based on the following chart data, provide a career and professional life analysis:

## Chart Information
- **Lagna (Ascendant)**: $lagna
- **10th House Lord**: $tenth_lord in $tenth_lord_sign (House $tenth_lord_house)
- **Sun Position**: $sun_sign in House $sun_house
- **Saturn Position**: $saturn_sign in House $saturn_house
- **Mercury Position**: $mercury_sign in House $mercury_house
$yogas_section

## Current Period
- **Mahadasha**: $current_dasha
- **Antardasha**: $current_antardasha

## Analysis Request
Please analyze:
1. Overall career potential and suitable fields
2. Current period's influence on profession
3. Strengths to leverage
4. Challenges to be aware of
5. Timing for career moves

Provide your analysis based on classical Jyotish principles.""",
    variables=["lagna", "tenth_lord", "tenth_lord_sign", "tenth_lord_house",
               "sun_sign", "sun_house", "saturn_sign", "saturn_house",
               "mercury_sign", "mercury_house", "yogas_section",
               "current_dasha", "current_antardasha"]
)


RELATIONSHIP_PREDICTION_TEMPLATE = PromptTemplate(
    name="relationship_prediction",
    template="""Based on the following chart data, provide a relationship and marriage analysis:

## Chart Information
- **Lagna (Ascendant)**: $lagna
- **7th House Lord**: $seventh_lord in $seventh_lord_sign (House $seventh_lord_house)
- **Venus Position**: $venus_sign in House $venus_house ($venus_dignity)
- **Jupiter Position**: $jupiter_sign in House $jupiter_house
- **Moon Position**: $moon_sign in House $moon_house
$yogas_section

## Current Period
- **Mahadasha**: $current_dasha
- **Antardasha**: $current_antardasha

## Analysis Request
Please analyze:
1. Nature of partnerships and marriage potential
2. Qualities in spouse/partner
3. Timing for relationship milestones
4. Harmony factors and potential challenges
5. Current period's influence on relationships

Consider both Parashari and any relevant Jaimini principles.""",
    variables=["lagna", "seventh_lord", "seventh_lord_sign", "seventh_lord_house",
               "venus_sign", "venus_house", "venus_dignity",
               "jupiter_sign", "jupiter_house", "moon_sign", "moon_house",
               "yogas_section", "current_dasha", "current_antardasha"]
)


WEALTH_PREDICTION_TEMPLATE = PromptTemplate(
    name="wealth_prediction",
    template="""Based on the following chart data, provide a wealth and financial analysis:

## Chart Information
- **Lagna (Ascendant)**: $lagna
- **2nd House Lord**: $second_lord in $second_lord_sign (House $second_lord_house)
- **11th House Lord**: $eleventh_lord in $eleventh_lord_sign (House $eleventh_lord_house)
- **Jupiter Position**: $jupiter_sign in House $jupiter_house
- **Venus Position**: $venus_sign in House $venus_house
$yogas_section

## Current Period
- **Mahadasha**: $current_dasha

## Analysis Request
Please analyze:
1. Overall wealth potential and sources of income
2. Dhana Yogas present and their strength
3. Best periods for financial growth
4. Areas requiring caution
5. Wealth-building strategies aligned with the chart

Ground your analysis in classical wealth indicators.""",
    variables=["lagna", "second_lord", "second_lord_sign", "second_lord_house",
               "eleventh_lord", "eleventh_lord_sign", "eleventh_lord_house",
               "jupiter_sign", "jupiter_house", "venus_sign", "venus_house",
               "yogas_section", "current_dasha"]
)


HEALTH_PREDICTION_TEMPLATE = PromptTemplate(
    name="health_prediction",
    template="""Based on the following chart data, provide a health and vitality analysis:

## Chart Information
- **Lagna (Ascendant)**: $lagna
- **Lagna Lord**: $lagna_lord in $lagna_lord_sign (House $lagna_lord_house)
- **6th House Lord**: $sixth_lord in $sixth_lord_sign (House $sixth_lord_house)
- **Sun Position**: $sun_sign in House $sun_house
- **Moon Position**: $moon_sign in House $moon_house
- **Mars Position**: $mars_sign in House $mars_house

## Current Period
- **Mahadasha**: $current_dasha

## Analysis Request
Please analyze:
1. Constitutional strength and vitality
2. Areas of potential health concern
3. Favorable and challenging periods for health
4. Preventive measures suggested by the chart
5. Mind-body balance indicators

Note: This is for educational purposes only, not medical advice.""",
    variables=["lagna", "lagna_lord", "lagna_lord_sign", "lagna_lord_house",
               "sixth_lord", "sixth_lord_sign", "sixth_lord_house",
               "sun_sign", "sun_house", "moon_sign", "moon_house",
               "mars_sign", "mars_house", "current_dasha"]
)


TIMING_ANALYSIS_TEMPLATE = PromptTemplate(
    name="timing_analysis",
    template="""Based on the following chart and timing data, provide a dasha-transit analysis:

## Chart Information
- **Lagna (Ascendant)**: $lagna
- **Moon Sign**: $moon_sign
- **Nakshatra**: $nakshatra

## Current Dasha
- **Mahadasha**: $current_dasha (Lord's position: $dasha_lord_position)
- **Antardasha**: $current_antardasha
- **Mahadasha Period**: $dasha_period

## Query
$specific_query

## Analysis Request
Please analyze:
1. Current dasha period's general themes
2. Key events/themes this period is likely to activate
3. Favorable and challenging sub-periods
4. Important transits to watch
5. Optimal timing for the queried matter

Base your analysis on Vimshottari dasha principles and transit considerations.""",
    variables=["lagna", "moon_sign", "nakshatra", "current_dasha",
               "dasha_lord_position", "current_antardasha", "dasha_period",
               "specific_query"]
)


GENERAL_ANALYSIS_TEMPLATE = PromptTemplate(
    name="general_analysis",
    template="""Based on the following chart data, provide a comprehensive overview:

## Chart Information
- **Lagna (Ascendant)**: $lagna at $lagna_degree°
- **Moon Sign**: $moon_sign in Nakshatra $nakshatra
- **Sun Sign**: $sun_sign

## Planetary Positions
$planets_summary

## Yogas Present
$yogas_summary

## Current Period
- **Mahadasha**: $current_dasha
- **Antardasha**: $current_antardasha

## Analysis Request
Please provide:
1. Overall chart assessment and key themes
2. Primary strengths indicated
3. Areas for growth and attention
4. Current period analysis
5. General guidance aligned with chart patterns

Provide a balanced, holistic analysis.""",
    variables=["lagna", "lagna_degree", "moon_sign", "nakshatra", "sun_sign",
               "planets_summary", "yogas_summary", "current_dasha", "current_antardasha"]
)


# =============================================================================
# Response Format Templates
# =============================================================================

STRUCTURED_RESPONSE_TEMPLATE = """Please structure your response as follows:

## Summary
[2-3 sentence overview of the key findings]

## Key Factors
- **Positive**: [List supportive factors]
- **Challenging**: [List challenging factors]

## Analysis
[Detailed analysis with astrological reasoning]

## Timing
[Relevant timing information based on dasha/transits]

## Recommendations
[Practical suggestions aligned with the chart]

## Confidence Note
[Brief note on analysis confidence and any limitations]"""


CONCISE_RESPONSE_TEMPLATE = """Provide a concise response covering:
1. Main finding (1-2 sentences)
2. Key supporting factor
3. Key challenge
4. Timing indication
5. One practical suggestion"""


# =============================================================================
# Prompt Builder
# =============================================================================

class PromptBuilder:
    """Builds prompts from templates and chart data."""

    def __init__(self):
        """Initialize prompt builder."""
        self.templates = {
            "career": CAREER_PREDICTION_TEMPLATE,
            "relationship": RELATIONSHIP_PREDICTION_TEMPLATE,
            "wealth": WEALTH_PREDICTION_TEMPLATE,
            "health": HEALTH_PREDICTION_TEMPLATE,
            "timing": TIMING_ANALYSIS_TEMPLATE,
            "general": GENERAL_ANALYSIS_TEMPLATE
        }

        self.system_prompts = {
            "expert": JYOTISH_EXPERT_SYSTEM_PROMPT,
            "prediction": PREDICTION_ASSISTANT_PROMPT,
            "research": RESEARCH_ASSISTANT_PROMPT
        }

    def get_system_prompt(self, role: str = "expert") -> str:
        """Get system prompt for a role."""
        return self.system_prompts.get(role, JYOTISH_EXPERT_SYSTEM_PROMPT)

    def build_prediction_prompt(
        self,
        topic: str,
        chart_data: Dict,
        style: PromptStyle = PromptStyle.DETAILED
    ) -> str:
        """
        Build a prediction prompt from chart data.

        Args:
            topic: Prediction topic (career, relationship, etc.)
            chart_data: Chart data dictionary
            style: Response style

        Returns:
            Rendered prompt string
        """
        template = self.templates.get(topic, self.templates["general"])

        # Extract variables from chart data
        variables = self._extract_variables(chart_data, topic)

        # Render template
        prompt = template.render(**variables)

        # Add response format based on style
        if style == PromptStyle.CONCISE:
            prompt += "\n\n" + CONCISE_RESPONSE_TEMPLATE
        elif style == PromptStyle.DETAILED:
            prompt += "\n\n" + STRUCTURED_RESPONSE_TEMPLATE

        return prompt

    def _extract_variables(self, chart_data: Dict, topic: str) -> Dict:
        """Extract template variables from chart data."""
        planets = chart_data.get("planets", {})
        yogas = chart_data.get("yogas", [])
        dasha = chart_data.get("dasha", {})

        variables = {
            "lagna": chart_data.get("lagna", "Unknown"),
            "lagna_degree": chart_data.get("lagna_degree", 0),
            "nakshatra": chart_data.get("nakshatra", "Unknown"),
            "current_dasha": dasha.get("current_mahadasha", "Unknown"),
            "current_antardasha": dasha.get("current_antardasha", "Unknown"),
            "dasha_period": dasha.get("period", ""),
            "specific_query": chart_data.get("query", "General analysis")
        }

        # Extract planet positions
        for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
            planet_data = planets.get(planet, {})
            key_prefix = planet.lower()
            variables[f"{key_prefix}_sign"] = planet_data.get("sign", "Unknown")
            variables[f"{key_prefix}_house"] = planet_data.get("house", "")
            variables[f"{key_prefix}_dignity"] = planet_data.get("dignity", "")

        # Calculate house lords
        variables.update(self._calculate_house_lords(chart_data))

        # Format yogas
        variables["yogas_section"] = self._format_yogas(yogas)
        variables["yogas_summary"] = self._format_yogas_summary(yogas)

        # Planets summary
        variables["planets_summary"] = self._format_planets_summary(planets)

        # Dasha lord position
        dasha_lord = dasha.get("current_mahadasha", "")
        if dasha_lord and dasha_lord in planets:
            lord_data = planets[dasha_lord]
            variables["dasha_lord_position"] = f"{lord_data.get('sign', '')} in House {lord_data.get('house', '')}"
        else:
            variables["dasha_lord_position"] = "Unknown"

        return variables

    def _calculate_house_lords(self, chart_data: Dict) -> Dict:
        """Calculate house lords based on lagna."""
        lagna = chart_data.get("lagna", "Aries")
        planets = chart_data.get("planets", {})

        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                 "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

        sign_lords = {
            "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
            "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
            "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
            "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
        }

        lords = {}

        try:
            lagna_index = signs.index(lagna)
        except ValueError:
            lagna_index = 0

        for house in [1, 2, 6, 7, 10, 11]:
            house_sign_index = (lagna_index + house - 1) % 12
            house_sign = signs[house_sign_index]
            lord = sign_lords[house_sign]

            lord_data = planets.get(lord, {})

            house_name = {
                1: "lagna", 2: "second", 6: "sixth",
                7: "seventh", 10: "tenth", 11: "eleventh"
            }.get(house, str(house))

            lords[f"{house_name}_lord"] = lord
            lords[f"{house_name}_lord_sign"] = lord_data.get("sign", "Unknown")
            lords[f"{house_name}_lord_house"] = lord_data.get("house", "")

        return lords

    def _format_yogas(self, yogas: List[Dict]) -> str:
        """Format yogas for prompt."""
        if not yogas:
            return "- No major yogas identified"

        lines = ["## Yogas Present"]
        for yoga in yogas[:5]:
            name = yoga.get("name", "Unknown")
            strength = yoga.get("strength", "moderate")
            lines.append(f"- **{name}** ({strength})")

        return "\n".join(lines)

    def _format_yogas_summary(self, yogas: List[Dict]) -> str:
        """Format brief yoga summary."""
        if not yogas:
            return "No major yogas identified."

        yoga_names = [y.get("name", "") for y in yogas[:5]]
        return ", ".join(yoga_names)

    def _format_planets_summary(self, planets: Dict) -> str:
        """Format planets summary."""
        lines = []
        for planet, data in planets.items():
            sign = data.get("sign", "")
            house = data.get("house", "")
            dignity = data.get("dignity", "")

            line = f"- **{planet}**: {sign} (House {house})"
            if dignity:
                line += f" - {dignity}"
            lines.append(line)

        return "\n".join(lines)

    def build_followup_prompt(
        self,
        original_context: str,
        followup_question: str
    ) -> str:
        """Build a followup question prompt."""
        return f"""Based on our previous analysis:

{original_context}

The user has a follow-up question:
{followup_question}

Please address this specific question while maintaining context from the previous analysis."""


def create_prompt_builder() -> PromptBuilder:
    """Create a prompt builder instance."""
    return PromptBuilder()


def build_prediction_prompt(
    topic: str,
    chart_data: Dict,
    style: str = "detailed"
) -> str:
    """
    Convenience function to build a prediction prompt.

    Args:
        topic: Prediction topic
        chart_data: Chart data dict
        style: Response style

    Returns:
        Rendered prompt string
    """
    builder = PromptBuilder()
    style_enum = PromptStyle(style)
    return builder.build_prediction_prompt(topic, chart_data, style_enum)
