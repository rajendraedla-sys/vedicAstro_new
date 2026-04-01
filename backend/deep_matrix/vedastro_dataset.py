"""
VedAstro Dataset Integration
============================

Integrates the VedAstro Hugging Face datasets for ML training:
- 15000-Famous-People-Birth-Date-Location: Birth data with Rodden ratings
- 15000-Famous-People-Marriage-Divorce-Info: Marriage/divorce outcomes

These datasets provide ~15,800 real-world data points with:
- Verified birth times (Rodden AA rating)
- Life event outcomes (marriage success/failure)
- High data credibility ratings

Usage:
    from backend.deep_matrix.vedastro_dataset import VedAstroDataLoader

    loader = VedAstroDataLoader()
    birth_data = loader.load_birth_data()
    marriage_data = loader.load_marriage_data()
    training_pairs = loader.create_training_pairs()
"""

import json
import os
from datetime import datetime, date
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np

# Optional imports for HuggingFace datasets
try:
    from datasets import load_dataset
    HAS_DATASETS = True
except ImportError:
    HAS_DATASETS = False

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False


@dataclass
class FamousPerson:
    """Birth data for a famous person."""
    row_key: str
    name: str
    gender: str
    birth_time: datetime
    location_name: str
    longitude: float
    latitude: float
    timezone_offset: float
    rodden_rating: str = "Unknown"

    def to_chart_input(self) -> Dict[str, Any]:
        """Convert to chart computation input format."""
        return {
            "dob": self.birth_time.strftime("%Y-%m-%d"),
            "tob": self.birth_time.strftime("%H:%M"),
            "pob": self.location_name,
            "lat": self.latitude,
            "lon": self.longitude,
            "tz": self.timezone_offset
        }


@dataclass
class MarriageEvent:
    """Marriage/divorce event for a person."""
    person_id: str
    marriage_type: str  # Love, Arranged, Pragmatic, None, Unknown
    spouse_name: str
    marriage_date: Optional[date]
    divorce_date: Optional[date]
    outcome: str  # Happiness, Dissolution, Struggle, Ongoing, None, Unknown
    data_credibility: str  # high, medium, low

    @property
    def is_successful(self) -> bool:
        """Was this marriage successful?"""
        return self.outcome in ["Happiness", "Ongoing"]

    @property
    def is_divorced(self) -> bool:
        """Did this marriage end in divorce?"""
        return self.outcome == "Dissolution" or self.divorce_date is not None

    @property
    def outcome_score(self) -> float:
        """Numeric outcome score (0-1)."""
        scores = {
            "Happiness": 1.0,
            "Ongoing": 0.8,
            "Struggle": 0.4,
            "Dissolution": 0.2,
            "None": 0.5,
            "Unknown": 0.5,
            "N/A": 0.5
        }
        return scores.get(self.outcome, 0.5)


@dataclass
class TrainingPair:
    """A training data pair: birth data + life event."""
    person: FamousPerson
    event: MarriageEvent
    event_type: str = "marriage"
    feature_vector: Optional[np.ndarray] = None
    label: float = 0.5


class VedAstroDataLoader:
    """
    Loader for VedAstro HuggingFace datasets.

    Provides access to 15,800+ verified birth records with
    associated life events for ML training.
    """

    BIRTH_DATASET = "vedastro-org/15000-Famous-People-Birth-Date-Location"
    MARRIAGE_DATASET = "vedastro-org/15000-Famous-People-Marriage-Divorce-Info"

    def __init__(self, cache_dir: Optional[str] = None):
        """
        Initialize the data loader.

        Args:
            cache_dir: Directory for caching downloaded data
        """
        self.cache_dir = cache_dir or ".vedastro_cache"
        self._birth_data: Optional[List[FamousPerson]] = None
        self._marriage_data: Optional[Dict[str, List[MarriageEvent]]] = None

        if not HAS_DATASETS:
            print("Warning: 'datasets' package not installed. Install with: pip install datasets")

    def load_birth_data(self, limit: Optional[int] = None) -> List[FamousPerson]:
        """
        Load birth data from HuggingFace.

        Args:
            limit: Optional limit on number of records

        Returns:
            List of FamousPerson objects
        """
        if self._birth_data is not None:
            return self._birth_data[:limit] if limit else self._birth_data

        if not HAS_DATASETS:
            raise ImportError("datasets package required. Install with: pip install datasets")

        print(f"Loading birth data from {self.BIRTH_DATASET}...")
        dataset = load_dataset(self.BIRTH_DATASET, split="train")

        persons = []
        for row in dataset:
            try:
                person = self._parse_birth_row(row)
                if person:
                    persons.append(person)
            except Exception as e:
                continue  # Skip malformed records

        self._birth_data = persons
        print(f"Loaded {len(persons)} birth records")

        return persons[:limit] if limit else persons

    def load_marriage_data(self) -> Dict[str, List[MarriageEvent]]:
        """
        Load marriage/divorce data from HuggingFace.

        Returns:
            Dict mapping person_id to list of MarriageEvents
        """
        if self._marriage_data is not None:
            return self._marriage_data

        if not HAS_DATASETS:
            raise ImportError("datasets package required. Install with: pip install datasets")

        print(f"Loading marriage data from {self.MARRIAGE_DATASET}...")
        dataset = load_dataset(self.MARRIAGE_DATASET, split="train")

        marriage_map = {}
        for row in dataset:
            try:
                person_id = row.get("PartitionKey", "")
                events = self._parse_marriage_row(row, person_id)
                if events:
                    marriage_map[person_id] = events
            except Exception as e:
                continue

        self._marriage_data = marriage_map
        print(f"Loaded marriage data for {len(marriage_map)} people")

        return marriage_map

    def create_training_pairs(
        self,
        min_credibility: str = "medium",
        rodden_ratings: List[str] = ["AA", "A"],
        limit: Optional[int] = None
    ) -> List[TrainingPair]:
        """
        Create training pairs by matching birth data with life events.

        Args:
            min_credibility: Minimum data credibility (high, medium, low)
            rodden_ratings: Acceptable Rodden ratings for birth data
            limit: Maximum pairs to create

        Returns:
            List of TrainingPair objects
        """
        birth_data = self.load_birth_data()
        marriage_data = self.load_marriage_data()

        credibility_order = ["high", "medium", "low"]
        min_cred_idx = credibility_order.index(min_credibility)

        pairs = []
        for person in birth_data:
            # Filter by Rodden rating
            if person.rodden_rating not in rodden_ratings:
                continue

            # Find matching marriage events
            events = marriage_data.get(person.row_key, [])

            for event in events:
                # Filter by credibility
                event_cred_idx = credibility_order.index(event.data_credibility) \
                    if event.data_credibility in credibility_order else 2
                if event_cred_idx > min_cred_idx:
                    continue

                # Skip "None" or "Unknown" outcomes
                if event.outcome in ["None", "Unknown", "N/A"]:
                    continue

                pair = TrainingPair(
                    person=person,
                    event=event,
                    event_type="marriage",
                    label=event.outcome_score
                )
                pairs.append(pair)

                if limit and len(pairs) >= limit:
                    return pairs

        print(f"Created {len(pairs)} training pairs")
        return pairs

    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about the loaded data."""
        birth_data = self.load_birth_data()
        marriage_data = self.load_marriage_data()

        # Count outcomes
        outcome_counts = {}
        credibility_counts = {}
        marriage_type_counts = {}

        for events in marriage_data.values():
            for event in events:
                outcome_counts[event.outcome] = outcome_counts.get(event.outcome, 0) + 1
                credibility_counts[event.data_credibility] = credibility_counts.get(event.data_credibility, 0) + 1
                marriage_type_counts[event.marriage_type] = marriage_type_counts.get(event.marriage_type, 0) + 1

        # Count Rodden ratings
        rodden_counts = {}
        gender_counts = {}
        for person in birth_data:
            rodden_counts[person.rodden_rating] = rodden_counts.get(person.rodden_rating, 0) + 1
            gender_counts[person.gender] = gender_counts.get(person.gender, 0) + 1

        return {
            "total_people": len(birth_data),
            "people_with_marriage_data": len(marriage_data),
            "outcome_distribution": outcome_counts,
            "credibility_distribution": credibility_counts,
            "marriage_type_distribution": marriage_type_counts,
            "rodden_rating_distribution": rodden_counts,
            "gender_distribution": gender_counts
        }

    def _parse_birth_row(self, row: Dict) -> Optional[FamousPerson]:
        """Parse a birth data row."""
        try:
            birth_time_json = row.get("BirthTime", "{}")
            if isinstance(birth_time_json, str):
                birth_info = json.loads(birth_time_json)
            else:
                birth_info = birth_time_json

            # Parse StdTime: "19:55 26/06/1954 +01:00"
            std_time = birth_info.get("StdTime", "")
            time_parts = std_time.split(" ")
            if len(time_parts) < 3:
                return None

            time_str = time_parts[0]  # HH:MM
            date_str = time_parts[1]  # DD/MM/YYYY
            tz_str = time_parts[2] if len(time_parts) > 2 else "+00:00"

            # Parse date and time
            day, month, year = date_str.split("/")
            hour, minute = time_str.split(":")

            birth_dt = datetime(
                int(year), int(month), int(day),
                int(hour), int(minute)
            )

            # Parse timezone offset
            tz_sign = 1 if tz_str.startswith("+") else -1
            tz_parts = tz_str[1:].split(":")
            tz_offset = tz_sign * (int(tz_parts[0]) + int(tz_parts[1]) / 60)

            # Parse location
            location = birth_info.get("Location", {})

            # Parse Rodden rating from notes
            notes = row.get("Notes", "{}")
            if isinstance(notes, str):
                try:
                    notes_dict = json.loads(notes.replace("'", '"'))
                    rodden = notes_dict.get("rodden", "Unknown")
                except:
                    rodden = "Unknown"
            else:
                rodden = notes.get("rodden", "Unknown") if isinstance(notes, dict) else "Unknown"

            return FamousPerson(
                row_key=row.get("RowKey", ""),
                name=row.get("Name", ""),
                gender=row.get("Gender", "Unknown"),
                birth_time=birth_dt,
                location_name=location.get("Name", "Unknown"),
                longitude=float(location.get("Longitude", 0)),
                latitude=float(location.get("Latitude", 0)),
                timezone_offset=tz_offset,
                rodden_rating=rodden
            )
        except Exception as e:
            return None

    def _parse_marriage_row(self, row: Dict, person_id: str) -> List[MarriageEvent]:
        """Parse a marriage data row."""
        events = []

        try:
            info = row.get("Info", "{}")
            if isinstance(info, str):
                info_dict = json.loads(info)
            else:
                info_dict = info

            marriages = info_dict.get("marriages", [])

            for m in marriages:
                # Parse marriage date
                marriage_date = None
                m_date_str = m.get("marriageDate", "")
                if m_date_str and m_date_str not in ["None", "Unknown", "N/A", "Not Available", ""]:
                    marriage_date = self._parse_date(m_date_str)

                # Parse divorce date
                divorce_date = None
                d_date_str = m.get("divorceDate", "")
                if d_date_str and d_date_str not in ["None", "Unknown", "N/A", "Not Applicable", "null", ""]:
                    divorce_date = self._parse_date(d_date_str)

                event = MarriageEvent(
                    person_id=person_id,
                    marriage_type=m.get("type", "Unknown"),
                    spouse_name=m.get("spouse", ""),
                    marriage_date=marriage_date,
                    divorce_date=divorce_date,
                    outcome=m.get("outcome", "Unknown"),
                    data_credibility=m.get("dataCredibility", "medium")
                )
                events.append(event)
        except Exception as e:
            pass

        return events

    def _parse_date(self, date_str: str) -> Optional[date]:
        """Parse a date string in various formats."""
        if not date_str or date_str in ["None", "Unknown", "N/A"]:
            return None

        # Try DD/MM/YYYY
        try:
            parts = date_str.split("/")
            if len(parts) == 3:
                return date(int(parts[2]), int(parts[1]), int(parts[0]))
        except:
            pass

        # Try just year
        try:
            year = int(date_str)
            if 1800 < year < 2100:
                return date(year, 6, 15)  # Approximate to mid-year
        except:
            pass

        return None


class VedAstroFeatureGenerator:
    """
    Generate Deep Matrix features for VedAstro data.

    Connects VedAstro birth data to our feature extraction pipeline.
    """

    def __init__(self):
        from .feature_extractor import DeepMatrixExtractor
        from ..chart_service import compute_chart

        self.extractor = DeepMatrixExtractor()
        self.compute_chart = compute_chart

    def generate_features_for_person(
        self,
        person: FamousPerson,
        event_date: Optional[date] = None
    ) -> Optional[np.ndarray]:
        """
        Generate feature vector for a person at an event date.

        Args:
            person: FamousPerson object
            event_date: Date to compute features for (default: birth date)

        Returns:
            Feature vector or None if computation fails
        """
        try:
            # Compute chart
            chart_input = person.to_chart_input()
            chart_digest = self.compute_chart(
                chart_input["dob"],
                chart_input["tob"],
                chart_input["pob"],
                "lahiri"
            )

            # Determine target date
            if event_date:
                target_dt = datetime.combine(event_date, datetime.min.time())
            else:
                target_dt = person.birth_time

            # Extract features
            features = self.extractor.extract(
                chart_digest,
                target_date=target_dt,
                dob=chart_input["dob"],
                include_extended=True
            )

            return features.full_vector

        except Exception as e:
            print(f"Feature generation failed for {person.name}: {e}")
            return None

    def generate_training_dataset(
        self,
        pairs: List[TrainingPair],
        progress_callback=None
    ) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Generate training dataset from training pairs.

        Args:
            pairs: List of TrainingPair objects
            progress_callback: Optional callback(current, total)

        Returns:
            (features_matrix, labels, person_ids)
        """
        features_list = []
        labels_list = []
        person_ids = []

        for i, pair in enumerate(pairs):
            if progress_callback:
                progress_callback(i + 1, len(pairs))

            # Use marriage date if available, otherwise birth date
            event_date = pair.event.marriage_date

            feature_vector = self.generate_features_for_person(
                pair.person,
                event_date
            )

            if feature_vector is not None:
                features_list.append(feature_vector)
                labels_list.append(pair.label)
                person_ids.append(pair.person.row_key)

        if not features_list:
            return np.array([]), np.array([]), []

        return (
            np.array(features_list, dtype=np.float32),
            np.array(labels_list, dtype=np.float32),
            person_ids
        )


# ============================================
# CLI for testing
# ============================================

async def download_and_cache_datasets(output_dir: str = "vedastro_data"):
    """Download datasets and cache locally."""
    loader = VedAstroDataLoader(cache_dir=output_dir)

    print("Loading birth data...")
    birth_data = loader.load_birth_data()

    print("Loading marriage data...")
    marriage_data = loader.load_marriage_data()

    print("\nStatistics:")
    stats = loader.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    print("\nCreating training pairs...")
    pairs = loader.create_training_pairs(
        min_credibility="high",
        rodden_ratings=["AA", "A"]
    )

    print(f"\nTotal high-quality training pairs: {len(pairs)}")

    # Sample outcomes
    outcomes = {}
    for pair in pairs:
        outcomes[pair.event.outcome] = outcomes.get(pair.event.outcome, 0) + 1
    print(f"Outcome distribution: {outcomes}")

    return pairs


if __name__ == "__main__":
    import asyncio
    asyncio.run(download_and_cache_datasets())
