"""
Chart Embedding Model (512-dimensional)

Converts a chart_digest into a 512-dimensional vector for similarity search.
Used by the Nadi Engine for pattern matching against famous charts.

Feature Groups (512 total):
- Planet positions (108 dims): 9 planets × 12 features
- House features (96 dims): 12 houses × 8 features
- Yoga indicators (100 dims): Top 100 yogas one-hot
- Aspect matrix (72 dims): Key aspects between planets
- Dasha features (36 dims): Current dasha configuration
- Special degrees (50 dims): Vargottama, Pushkara, Gandanta
- Strength scores (50 dims): Shadbala and Ashtakavarga
"""

from typing import Dict, List, Optional, Tuple
import numpy as np
from dataclasses import dataclass


# Constants
EMBEDDING_DIM = 512

# Planet and sign mappings
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

SIGN_TO_IDX = {sign: i for i, sign in enumerate(SIGNS)}
PLANET_TO_IDX = {planet: i for i, planet in enumerate(PLANETS)}

# Top 100 yogas for embedding (one-hot encoding)
TOP_YOGAS = [
    "Gaja-Kesari", "Budhaditya", "Neechabhanga Raja", "Viparita Raja",
    "Hamsa", "Malavya", "Bhadra", "Ruchaka", "Shasha",
    "Chandra-Mangala", "Lakshmi", "Saraswati", "Dhana", "Raja",
    "Amala", "Parvata", "Kahala", "Chamara", "Shankha",
    "Bheri", "Mridanga", "Adhi", "Voshi", "Vesi",
    "Ubhayachari", "Sunapha", "Anapha", "Durudhara", "Kemadruma",
    "Chandra-Adhi", "Gajakesari", "Pushkala", "Mahabhagya",
    "Vasumati", "Sreenatha", "Kalanidhi", "Akhanda-Samrajya",
    "Simhasana", "Kusuma", "Chatussagara", "Musala",
    "Danda", "Nala", "Maala", "Sarpa", "Gada", "Sakata",
    "Vihaga", "Shringataka", "Hala", "Vajra", "Yava",
    "Kamala", "Vapi", "Yupa", "Ishu", "Shakti", "Dhanush",
    "Nauka", "Koota", "Chhatra", "Chapa", "Ardhachandra",
    "Chakra", "Samudra", "Veena", "Damini", "Paasha",
    "Kedara", "Shula", "Yuga", "Gola", "Srik", "Sarvatobhadra",
    "Shubha-Kartari", "Papa-Kartari", "Kala-Sarpa", "Kala-Amrita",
    "Graha-Malika", "Nabhasa-Rajju", "Daridra", "Harsha",
    "Sarala", "Vimala", "Parijata", "Uttamadi", "Gopura",
    "Simhasana", "Parvata", "Devaloka", "Brahmaloka",
    "Sakti-Yoga", "Dipa", "Kutumbha", "Arishta", "Balarishta",
    "Madhya", "Poorna", "Maha", "Alpaayu", "Madhyaayu", "Deerghayu"
]

YOGA_TO_IDX = {yoga: i for i, yoga in enumerate(TOP_YOGAS[:100])}


@dataclass
class ChartEmbedding:
    """Container for chart embedding with metadata."""
    vector: np.ndarray
    chart_hash: str
    user_id: Optional[int]
    created_at: str
    feature_summary: Dict


class ChartEmbeddingModel:
    """
    Generates 512-dimensional embeddings from chart digests.
    """

    def __init__(self):
        """Initialize the embedding model."""
        self.dim = EMBEDDING_DIM

    def generate_embedding(self, chart_digest: Dict) -> np.ndarray:
        """
        Generate 512-dim embedding from chart digest.

        Args:
            chart_digest: Complete chart data

        Returns:
            512-dimensional numpy array (normalized)
        """
        features = []

        # 1. Planet position features (108 dims)
        planet_features = self._encode_planets(chart_digest.get("planets", {}))
        features.extend(planet_features)

        # 2. House features (96 dims)
        house_features = self._encode_houses(chart_digest)
        features.extend(house_features)

        # 3. Yoga indicators (100 dims)
        yoga_features = self._encode_yogas(chart_digest.get("yogas", []))
        features.extend(yoga_features)

        # 4. Aspect matrix (72 dims)
        aspect_features = self._encode_aspects(chart_digest.get("planets", {}))
        features.extend(aspect_features)

        # 5. Dasha features (36 dims)
        dasha_features = self._encode_dasha(chart_digest.get("active_dasha", {}))
        features.extend(dasha_features)

        # 6. Special degree features (50 dims)
        degree_features = self._encode_special_degrees(chart_digest)
        features.extend(degree_features)

        # 7. Strength scores (50 dims)
        strength_features = self._encode_strengths(chart_digest)
        features.extend(strength_features)

        # Pad or truncate to exactly 512 dimensions
        embedding = np.array(features, dtype=np.float32)

        if len(embedding) < self.dim:
            embedding = np.pad(embedding, (0, self.dim - len(embedding)))
        elif len(embedding) > self.dim:
            embedding = embedding[:self.dim]

        # L2 normalize
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm

        return embedding

    def _encode_planets(self, planets: Dict) -> List[float]:
        """
        Encode planet positions (108 dimensions).

        Per planet (12 features):
        - Sign one-hot (12 dims compressed to 4 using element encoding)
        - House position (1 dim, normalized)
        - Degree in sign (1 dim, normalized)
        - Dignity score (1 dim)
        - Retrograde flag (1 dim)
        - Nakshatra index (1 dim, normalized)
        - Pada (1 dim, normalized)
        - Combust flag (1 dim)
        - Strength indicator (1 dim)
        """
        features = []

        for planet in PLANETS:
            if planet in planets:
                data = planets[planet]

                # Sign encoding (4 dims using element + modality)
                sign = data.get("sign", "Aries")
                sign_idx = SIGN_TO_IDX.get(sign, 0)
                # Element: Fire(0), Earth(1), Air(2), Water(3)
                element = sign_idx % 4
                # Modality: Cardinal(0), Fixed(1), Mutable(2)
                modality = sign_idx % 3
                features.extend([
                    element / 3.0,
                    modality / 2.0,
                    (sign_idx % 6) / 5.0,
                    sign_idx / 11.0
                ])

                # House position (1 dim)
                house = data.get("house", 1)
                features.append((house - 1) / 11.0)

                # Degree in sign (1 dim)
                degree = data.get("degree", 15)
                features.append(degree / 30.0)

                # Dignity score (1 dim)
                dignity = data.get("dignity", "neutral")
                dignity_score = {
                    "exalted": 1.0, "moolatrikona": 0.85, "own": 0.7,
                    "friend": 0.55, "neutral": 0.4,
                    "enemy": 0.25, "debilitated": 0.0
                }.get(dignity, 0.4)
                features.append(dignity_score)

                # Retrograde (1 dim)
                is_retro = 1.0 if data.get("is_retrograde", False) else 0.0
                features.append(is_retro)

                # Nakshatra (1 dim)
                longitude = data.get("longitude", 0)
                nakshatra_idx = int(longitude / 13.333333) % 27
                features.append(nakshatra_idx / 26.0)

                # Pada (1 dim)
                pada = int((longitude % 13.333333) / 3.333333) + 1
                features.append((pada - 1) / 3.0)

                # Combust (1 dim)
                is_combust = 1.0 if data.get("is_combust", False) else 0.0
                features.append(is_combust)

                # Strength indicator (1 dim)
                strength = data.get("strength", 0.5)
                if isinstance(strength, (int, float)):
                    features.append(min(1.0, strength))
                else:
                    features.append(0.5)
            else:
                # Padding for missing planet
                features.extend([0.0] * 12)

        return features

    def _encode_houses(self, chart_digest: Dict) -> List[float]:
        """
        Encode house features (96 dimensions).

        Per house (8 features):
        - Lord placement house (1 dim)
        - Number of planets (1 dim)
        - Aspect count (1 dim)
        - Benefic/malefic ratio (1 dim)
        - Special house flags (4 dims for kendra/trikona/dusthana/upachaya)
        """
        features = []
        planets = chart_digest.get("planets", {})
        house_lords = chart_digest.get("house_lords", {})

        # Count planets per house
        planets_per_house = {i: 0 for i in range(1, 13)}
        for planet, data in planets.items():
            if planet != "Lagna":
                house = data.get("house", 1)
                planets_per_house[house] = planets_per_house.get(house, 0) + 1

        for house in range(1, 13):
            # Lord placement (1 dim)
            lord = house_lords.get(str(house), "")
            if lord and lord in planets:
                lord_house = planets[lord].get("house", house)
                features.append((lord_house - 1) / 11.0)
            else:
                features.append(0.5)

            # Number of planets (1 dim)
            num_planets = planets_per_house.get(house, 0)
            features.append(min(1.0, num_planets / 4.0))

            # Aspect count placeholder (1 dim)
            features.append(0.3)  # Default

            # Benefic/malefic ratio placeholder (1 dim)
            features.append(0.5)

            # Special house flags (4 dims)
            is_kendra = 1.0 if house in [1, 4, 7, 10] else 0.0
            is_trikona = 1.0 if house in [1, 5, 9] else 0.0
            is_dusthana = 1.0 if house in [6, 8, 12] else 0.0
            is_upachaya = 1.0 if house in [3, 6, 10, 11] else 0.0
            features.extend([is_kendra, is_trikona, is_dusthana, is_upachaya])

        return features

    def _encode_yogas(self, yogas: List) -> List[float]:
        """
        Encode yoga presence (100 dimensions).

        One-hot encoding for top 100 yogas.
        """
        features = [0.0] * 100

        for yoga in yogas:
            yoga_name = yoga.get("name", "") if isinstance(yoga, dict) else str(yoga)
            if yoga_name in YOGA_TO_IDX:
                idx = YOGA_TO_IDX[yoga_name]
                features[idx] = 1.0

        return features

    def _encode_aspects(self, planets: Dict) -> List[float]:
        """
        Encode aspect matrix (72 dimensions).

        8 major aspects × 9 planets = 72 dims
        """
        features = []

        # Simplified: encode aspects based on house distances
        planet_houses = {}
        for planet, data in planets.items():
            if planet in PLANETS:
                planet_houses[planet] = data.get("house", 1)

        for planet in PLANETS[:8]:  # Exclude Ketu for aspect encoding
            p_house = planet_houses.get(planet, 1)

            # Check aspects to 8 key positions (1, 4, 5, 7, 8, 9, 10, 12)
            for target_offset in [0, 3, 4, 6, 7, 8, 9, 11]:
                target_house = ((p_house - 1 + target_offset) % 12) + 1

                # Check if any planet is in target house
                has_aspect = 0.0
                for other_planet, other_house in planet_houses.items():
                    if other_house == target_house and other_planet != planet:
                        has_aspect = 1.0
                        break
                features.append(has_aspect)

        # Pad to 72
        while len(features) < 72:
            features.append(0.0)

        return features[:72]

    def _encode_dasha(self, active_dasha: Dict) -> List[float]:
        """
        Encode dasha configuration (36 dimensions).

        - Maha dasha planet (9 dims one-hot)
        - Antar dasha planet (9 dims one-hot)
        - Pratyantar dasha planet (9 dims one-hot)
        - Period progress (3 dims)
        - Dasha balance features (6 dims)
        """
        features = []

        # Maha dasha (9 dims)
        maha = active_dasha.get("maha_dasha", "")
        maha_onehot = [0.0] * 9
        if maha in PLANET_TO_IDX:
            maha_onehot[PLANET_TO_IDX[maha]] = 1.0
        features.extend(maha_onehot)

        # Antar dasha (9 dims)
        antar = active_dasha.get("antar_dasha", "")
        antar_onehot = [0.0] * 9
        if antar in PLANET_TO_IDX:
            antar_onehot[PLANET_TO_IDX[antar]] = 1.0
        features.extend(antar_onehot)

        # Pratyantar dasha (9 dims)
        pratyantar = active_dasha.get("pratyantar_dasha", "")
        pratyantar_onehot = [0.0] * 9
        if pratyantar in PLANET_TO_IDX:
            pratyantar_onehot[PLANET_TO_IDX[pratyantar]] = 1.0
        features.extend(pratyantar_onehot)

        # Period progress (3 dims)
        features.append(active_dasha.get("maha_progress", 0.5))
        features.append(active_dasha.get("antar_progress", 0.5))
        features.append(active_dasha.get("pratyantar_progress", 0.5))

        # Dasha balance (6 dims)
        features.extend([0.5] * 6)  # Placeholder

        return features

    def _encode_special_degrees(self, chart_digest: Dict) -> List[float]:
        """
        Encode special degree features (50 dimensions).

        - Vargottama planets (9 dims)
        - Pushkara positions (9 dims)
        - Gandanta positions (9 dims)
        - Combustion status (9 dims)
        - Exact aspects (14 dims)
        """
        features = []
        planets = chart_digest.get("planets", {})

        # Vargottama (9 dims)
        for planet in PLANETS:
            if planet in planets:
                is_vargo = planets[planet].get("is_vargottama", False)
                features.append(1.0 if is_vargo else 0.0)
            else:
                features.append(0.0)

        # Pushkara (9 dims)
        for planet in PLANETS:
            if planet in planets:
                is_pushkara = planets[planet].get("is_pushkara", False)
                features.append(1.0 if is_pushkara else 0.0)
            else:
                features.append(0.0)

        # Gandanta (9 dims)
        for planet in PLANETS:
            if planet in planets:
                is_gandanta = planets[planet].get("is_gandanta", False)
                features.append(1.0 if is_gandanta else 0.0)
            else:
                features.append(0.0)

        # Combustion (9 dims)
        for planet in PLANETS:
            if planet in planets:
                is_combust = planets[planet].get("is_combust", False)
                features.append(1.0 if is_combust else 0.0)
            else:
                features.append(0.0)

        # Exact aspects (14 dims)
        features.extend([0.0] * 14)  # Placeholder

        return features

    def _encode_strengths(self, chart_digest: Dict) -> List[float]:
        """
        Encode strength scores (50 dimensions).

        - Shadbala per planet (7 dims)
        - Ashtakavarga per house (12 dims)
        - Planet totals from Ashtakavarga (7 dims)
        - Strength ratios (7 dims)
        - General strength indicators (17 dims)
        """
        features = []

        # Shadbala (7 dims)
        shadbala = chart_digest.get("shadbala", {})
        if isinstance(shadbala, dict) and "planets" in shadbala:
            for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
                if planet in shadbala["planets"]:
                    ratio = shadbala["planets"][planet].get("strength_ratio", 1.0)
                    features.append(min(1.0, ratio / 2.0))
                else:
                    features.append(0.5)
        else:
            features.extend([0.5] * 7)

        # Ashtakavarga per house (12 dims)
        ashtakavarga = chart_digest.get("ashtakavarga", {})
        if isinstance(ashtakavarga, dict) and "sarvashtakavarga" in ashtakavarga:
            sav = ashtakavarga["sarvashtakavarga"]
            for house in range(1, 13):
                bindus = sav.get(house, 28)
                features.append(bindus / 56.0)  # Max ~56 bindus per house
        else:
            features.extend([0.5] * 12)

        # Planet totals (7 dims)
        if isinstance(ashtakavarga, dict) and "planet_totals" in ashtakavarga:
            for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
                total = ashtakavarga["planet_totals"].get(planet, 48)
                features.append(total / 96.0)  # Max ~96 per planet
        else:
            features.extend([0.5] * 7)

        # Strength ratios (7 dims)
        features.extend([0.5] * 7)

        # General indicators (17 dims)
        features.extend([0.5] * 17)

        return features

    def compute_similarity(
        self,
        embedding1: np.ndarray,
        embedding2: np.ndarray
    ) -> float:
        """
        Compute cosine similarity between two embeddings.

        Args:
            embedding1: First 512-dim embedding
            embedding2: Second 512-dim embedding

        Returns:
            Similarity score (0 to 1)
        """
        dot = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot / (norm1 * norm2))

    def generate_chart_hash(self, chart_digest: Dict) -> str:
        """
        Generate a unique hash for the chart.

        Based on planet positions and lagna.
        """
        import hashlib

        key_data = []
        key_data.append(chart_digest.get("lagna", ""))

        for planet in PLANETS:
            if planet in chart_digest.get("planets", {}):
                data = chart_digest["planets"][planet]
                key_data.append(f"{planet}:{data.get('sign', '')}:{data.get('house', '')}")

        hash_input = "|".join(key_data)
        return hashlib.md5(hash_input.encode()).hexdigest()[:16]


def generate_chart_embedding(chart_digest: Dict) -> np.ndarray:
    """
    Convenience function to generate chart embedding.

    Args:
        chart_digest: Complete chart data

    Returns:
        512-dimensional numpy array
    """
    model = ChartEmbeddingModel()
    return model.generate_embedding(chart_digest)


def compute_chart_similarity(
    chart1: Dict,
    chart2: Dict
) -> float:
    """
    Compute similarity between two charts.

    Args:
        chart1: First chart digest
        chart2: Second chart digest

    Returns:
        Similarity score (0 to 1)
    """
    model = ChartEmbeddingModel()
    emb1 = model.generate_embedding(chart1)
    emb2 = model.generate_embedding(chart2)
    return model.compute_similarity(emb1, emb2)
