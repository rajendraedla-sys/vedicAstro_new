"""
Famous Charts Database

Contains verified horoscopes of notable individuals for pattern matching.
Each entry includes:
- Birth data and chart
- Life events and outcomes
- Pre-computed embeddings
- Evidence for predictions

This serves as the reference database for the Nadi Engine.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class FamousChart:
    """A verified famous horoscope."""
    id: str
    name: str
    birth_date: str
    birth_time: str
    birth_place: str
    category: str  # "leader", "scientist", "artist", "entrepreneur", etc.
    chart_data: Dict
    life_events: List[Dict]
    outcomes: Dict
    verified: bool
    source: str
    notes: str = ""


# Categories for famous charts
CATEGORIES = [
    "political_leader",
    "business_leader",
    "scientist",
    "artist",
    "musician",
    "writer",
    "philosopher",
    "spiritual_leader",
    "sports_star",
    "actor",
    "inventor",
    "military_leader",
    "reformer",
    "criminal",  # For understanding negative patterns
    "historical_figure"
]


# Sample famous charts (illustrative - would be expanded to 1000+)
SAMPLE_FAMOUS_CHARTS = [
    {
        "id": "mahatma_gandhi",
        "name": "Mahatma Gandhi",
        "birth_date": "1869-10-02",
        "birth_time": "07:33",
        "birth_place": "Porbandar, Gujarat, India",
        "category": "political_leader",
        "chart_data": {
            "lagna": "Libra",
            "lagna_degree": 29.5,
            "planets": {
                "Sun": {"sign": "Virgo", "house": 12, "degree": 15.5},
                "Moon": {"sign": "Leo", "house": 11, "degree": 28.0},
                "Mars": {"sign": "Libra", "house": 1, "degree": 26.0, "is_vargottama": True},
                "Mercury": {"sign": "Libra", "house": 1, "degree": 11.0},
                "Jupiter": {"sign": "Aries", "house": 7, "degree": 28.0},
                "Venus": {"sign": "Libra", "house": 1, "degree": 23.0},
                "Saturn": {"sign": "Scorpio", "house": 2, "degree": 20.0},
                "Rahu": {"sign": "Cancer", "house": 10, "degree": 12.0},
                "Ketu": {"sign": "Capricorn", "house": 4, "degree": 12.0}
            },
            "yogas": [
                {"name": "Raja", "planets": ["Venus", "Saturn"], "strength": "strong"},
                {"name": "Budhaditya", "planets": ["Sun", "Mercury"], "strength": "moderate"}
            ],
            "nakshatra": "Purva Phalguni",
            "nakshatra_lord": "Venus"
        },
        "life_events": [
            {"category": "education", "age": 19, "description": "Law studies in London", "impact": "major"},
            {"category": "career_start", "age": 24, "description": "Legal career begins in South Africa", "impact": "major"},
            {"category": "spiritual_event", "age": 37, "description": "Adopts Satyagraha philosophy", "impact": "major"},
            {"category": "recognition", "age": 51, "description": "Becomes leader of Indian independence movement", "impact": "major"},
            {"category": "family_death", "age": 78, "description": "Assassination", "impact": "major"}
        ],
        "outcomes": {
            "career": {"industry": "politics", "level": "leader", "international_fame": True},
            "legacy": "Father of the Nation",
            "marriage": {"status": "married", "children": 4},
            "health": {"longevity": 78, "cause_of_death": "assassination"}
        },
        "verified": True,
        "source": "Historical records, autobiography"
    },
    {
        "id": "steve_jobs",
        "name": "Steve Jobs",
        "birth_date": "1955-02-24",
        "birth_time": "19:15",
        "birth_place": "San Francisco, California, USA",
        "category": "business_leader",
        "chart_data": {
            "lagna": "Virgo",
            "lagna_degree": 8.0,
            "planets": {
                "Sun": {"sign": "Aquarius", "house": 6, "degree": 12.0},
                "Moon": {"sign": "Aries", "house": 8, "degree": 14.0},
                "Mars": {"sign": "Aries", "house": 8, "degree": 5.0, "dignity": "own"},
                "Mercury": {"sign": "Aquarius", "house": 6, "degree": 24.0},
                "Jupiter": {"sign": "Cancer", "house": 11, "degree": 5.0, "dignity": "exalted"},
                "Venus": {"sign": "Capricorn", "house": 5, "degree": 28.0},
                "Saturn": {"sign": "Libra", "house": 2, "degree": 28.0, "dignity": "exalted"},
                "Rahu": {"sign": "Sagittarius", "house": 4, "degree": 7.0},
                "Ketu": {"sign": "Gemini", "house": 10, "degree": 7.0}
            },
            "yogas": [
                {"name": "Gaja-Kesari", "planets": ["Jupiter", "Moon"], "strength": "moderate"},
                {"name": "Dhana", "planets": ["Jupiter", "Venus"], "strength": "strong"}
            ],
            "nakshatra": "Bharani",
            "nakshatra_lord": "Venus"
        },
        "life_events": [
            {"category": "career_start", "age": 21, "description": "Co-founded Apple", "impact": "major"},
            {"category": "career_change", "age": 30, "description": "Ousted from Apple", "impact": "major"},
            {"category": "career_change", "age": 42, "description": "Returns to Apple as CEO", "impact": "major"},
            {"category": "health_crisis", "age": 49, "description": "Pancreatic cancer diagnosis", "impact": "major"},
            {"category": "recognition", "age": 52, "description": "iPhone launch - revolutionizes mobile", "impact": "major"}
        ],
        "outcomes": {
            "career": {"industry": "technology", "level": "founder", "company": "Apple", "wealth": "billionaire"},
            "legacy": "Pioneer of personal computing and smartphones",
            "marriage": {"status": "married", "children": 4},
            "health": {"longevity": 56, "cause_of_death": "cancer"}
        },
        "verified": True,
        "source": "Biography, public records"
    },
    {
        "id": "albert_einstein",
        "name": "Albert Einstein",
        "birth_date": "1879-03-14",
        "birth_time": "11:30",
        "birth_place": "Ulm, Germany",
        "category": "scientist",
        "chart_data": {
            "lagna": "Cancer",
            "lagna_degree": 11.5,
            "planets": {
                "Sun": {"sign": "Pisces", "house": 9, "degree": 29.0},
                "Moon": {"sign": "Sagittarius", "house": 6, "degree": 20.0},
                "Mars": {"sign": "Capricorn", "house": 7, "degree": 3.0, "dignity": "exalted"},
                "Mercury": {"sign": "Pisces", "house": 9, "degree": 9.0},
                "Jupiter": {"sign": "Aquarius", "house": 8, "degree": 5.0},
                "Venus": {"sign": "Aries", "house": 10, "degree": 23.0},
                "Saturn": {"sign": "Pisces", "house": 9, "degree": 10.0},
                "Rahu": {"sign": "Capricorn", "house": 7, "degree": 23.0},
                "Ketu": {"sign": "Cancer", "house": 1, "degree": 23.0}
            },
            "yogas": [
                {"name": "Budhaditya", "planets": ["Sun", "Mercury"], "strength": "strong"},
                {"name": "Hamsa", "planets": ["Jupiter"], "strength": "moderate"}
            ],
            "nakshatra": "Purva Ashadha",
            "nakshatra_lord": "Venus"
        },
        "life_events": [
            {"category": "education", "age": 26, "description": "PhD in Physics", "impact": "major"},
            {"category": "recognition", "age": 26, "description": "Special Relativity published", "impact": "major"},
            {"category": "recognition", "age": 42, "description": "Nobel Prize in Physics", "impact": "major"},
            {"category": "relocation", "age": 54, "description": "Emigrates to USA", "impact": "major"}
        ],
        "outcomes": {
            "career": {"industry": "science", "level": "genius", "field": "physics"},
            "legacy": "Greatest physicist of 20th century",
            "marriage": {"status": "remarried", "children": 3},
            "health": {"longevity": 76}
        },
        "verified": True,
        "source": "Historical records"
    },
    {
        "id": "sachin_tendulkar",
        "name": "Sachin Tendulkar",
        "birth_date": "1973-04-24",
        "birth_time": "16:00",
        "birth_place": "Mumbai, Maharashtra, India",
        "category": "sports_star",
        "chart_data": {
            "lagna": "Virgo",
            "lagna_degree": 22.0,
            "planets": {
                "Sun": {"sign": "Aries", "house": 8, "degree": 10.0},
                "Moon": {"sign": "Virgo", "house": 1, "degree": 1.0},
                "Mars": {"sign": "Capricorn", "house": 5, "degree": 8.0, "dignity": "exalted"},
                "Mercury": {"sign": "Aries", "house": 8, "degree": 22.0},
                "Jupiter": {"sign": "Capricorn", "house": 5, "degree": 26.0},
                "Venus": {"sign": "Pisces", "house": 7, "degree": 17.0, "dignity": "exalted"},
                "Saturn": {"sign": "Taurus", "house": 9, "degree": 15.0},
                "Rahu": {"sign": "Sagittarius", "house": 4, "degree": 29.0},
                "Ketu": {"sign": "Gemini", "house": 10, "degree": 29.0}
            },
            "yogas": [
                {"name": "Gaja-Kesari", "planets": ["Jupiter", "Moon"], "strength": "strong"},
                {"name": "Malavya", "planets": ["Venus"], "strength": "strong"}
            ],
            "nakshatra": "Uttara Phalguni",
            "nakshatra_lord": "Sun"
        },
        "life_events": [
            {"category": "career_start", "age": 16, "description": "International cricket debut", "impact": "major"},
            {"category": "recognition", "age": 24, "description": "Captaincy of Indian team", "impact": "major"},
            {"category": "recognition", "age": 38, "description": "World Cup victory", "impact": "major"},
            {"category": "recognition", "age": 40, "description": "Bharat Ratna award", "impact": "major"}
        ],
        "outcomes": {
            "career": {"industry": "sports", "level": "legend", "sport": "cricket"},
            "legacy": "Greatest cricketer of all time",
            "marriage": {"status": "married", "children": 2},
            "wealth": {"level": "wealthy"}
        },
        "verified": True,
        "source": "Public records"
    },
    {
        "id": "marie_curie",
        "name": "Marie Curie",
        "birth_date": "1867-11-07",
        "birth_time": "12:00",
        "birth_place": "Warsaw, Poland",
        "category": "scientist",
        "chart_data": {
            "lagna": "Capricorn",
            "lagna_degree": 15.0,
            "planets": {
                "Sun": {"sign": "Libra", "house": 10, "degree": 21.0},
                "Moon": {"sign": "Pisces", "house": 3, "degree": 8.0},
                "Mars": {"sign": "Leo", "house": 8, "degree": 25.0},
                "Mercury": {"sign": "Scorpio", "house": 11, "degree": 5.0},
                "Jupiter": {"sign": "Aquarius", "house": 2, "degree": 10.0},
                "Venus": {"sign": "Virgo", "house": 9, "degree": 28.0},
                "Saturn": {"sign": "Scorpio", "house": 11, "degree": 19.0},
                "Rahu": {"sign": "Cancer", "house": 7, "degree": 12.0},
                "Ketu": {"sign": "Capricorn", "house": 1, "degree": 12.0}
            },
            "yogas": [
                {"name": "Raja", "planets": ["Saturn", "Mercury"], "strength": "strong"},
                {"name": "Saraswati", "planets": ["Jupiter", "Mercury"], "strength": "moderate"}
            ],
            "nakshatra": "Revati",
            "nakshatra_lord": "Mercury"
        },
        "life_events": [
            {"category": "education", "age": 24, "description": "Moves to Paris for higher education", "impact": "major"},
            {"category": "recognition", "age": 36, "description": "First Nobel Prize (Physics)", "impact": "major"},
            {"category": "family_death", "age": 39, "description": "Husband Pierre dies", "impact": "major"},
            {"category": "recognition", "age": 44, "description": "Second Nobel Prize (Chemistry)", "impact": "major"}
        ],
        "outcomes": {
            "career": {"industry": "science", "level": "pioneer", "field": "physics_chemistry"},
            "legacy": "First woman to win Nobel Prize, only person to win in two sciences",
            "marriage": {"status": "widowed", "children": 2},
            "health": {"longevity": 66, "cause_of_death": "radiation_exposure"}
        },
        "verified": True,
        "source": "Historical records"
    }
]


class FamousChartsDatabase:
    """
    Database of famous charts for pattern matching.
    """

    def __init__(self):
        """Initialize with sample charts."""
        self._charts: Dict[str, FamousChart] = {}
        self._load_sample_charts()

    def _load_sample_charts(self):
        """Load sample famous charts."""
        for chart_data in SAMPLE_FAMOUS_CHARTS:
            chart = FamousChart(
                id=chart_data["id"],
                name=chart_data["name"],
                birth_date=chart_data["birth_date"],
                birth_time=chart_data["birth_time"],
                birth_place=chart_data["birth_place"],
                category=chart_data["category"],
                chart_data=chart_data["chart_data"],
                life_events=chart_data["life_events"],
                outcomes=chart_data["outcomes"],
                verified=chart_data["verified"],
                source=chart_data["source"]
            )
            self._charts[chart.id] = chart

    def add_chart(self, chart: FamousChart) -> bool:
        """Add a famous chart to the database."""
        self._charts[chart.id] = chart
        return True

    def get_chart(self, chart_id: str) -> Optional[FamousChart]:
        """Get a chart by ID."""
        return self._charts.get(chart_id)

    def get_all_charts(self) -> List[FamousChart]:
        """Get all charts."""
        return list(self._charts.values())

    def get_by_category(self, category: str) -> List[FamousChart]:
        """Get charts by category."""
        return [c for c in self._charts.values() if c.category == category]

    def get_by_lagna(self, lagna: str) -> List[FamousChart]:
        """Get charts by Lagna sign."""
        return [
            c for c in self._charts.values()
            if c.chart_data.get("lagna") == lagna
        ]

    def search_by_yoga(self, yoga_name: str) -> List[FamousChart]:
        """Search charts containing a specific yoga."""
        results = []
        for chart in self._charts.values():
            yogas = chart.chart_data.get("yogas", [])
            if any(y.get("name") == yoga_name for y in yogas):
                results.append(chart)
        return results

    def get_chart_count(self) -> int:
        """Get total number of charts."""
        return len(self._charts)

    def export_for_embedding(self) -> List[Dict]:
        """Export charts in format suitable for embedding."""
        exports = []
        for chart in self._charts.values():
            exports.append({
                "profile_id": chart.id,
                "name": chart.name,
                "chart_digest": chart.chart_data,
                "life_profile": {
                    "career": chart.outcomes.get("career", {}),
                    "relationships": chart.outcomes.get("marriage", {}),
                    "life_events": chart.life_events
                },
                "outcomes": chart.outcomes,
                "metadata": {
                    "category": chart.category,
                    "verified": chart.verified,
                    "source": chart.source
                }
            })
        return exports


def get_famous_charts_db() -> FamousChartsDatabase:
    """Get the famous charts database instance."""
    return FamousChartsDatabase()


def seed_nadi_engine(search_engine) -> int:
    """
    Seed the Nadi search engine with famous charts.

    Args:
        search_engine: NadiSearchEngine instance

    Returns:
        Number of profiles added
    """
    db = FamousChartsDatabase()
    count = 0

    for export in db.export_for_embedding():
        success = search_engine.add_profile(
            profile_id=export["profile_id"],
            name=export["name"],
            chart_digest=export["chart_digest"],
            life_profile=export["life_profile"],
            outcomes=export["outcomes"],
            metadata=export["metadata"]
        )
        if success:
            count += 1

    return count
