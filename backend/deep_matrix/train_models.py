"""
Deep Matrix ML Model Training
=============================

Comprehensive training pipeline using all available data sources:
1. VedAstro HuggingFace datasets (15,800 famous people)
2. PVR case studies (real charts with dasha reasoning)
3. Extracted knowledge rules (16K+ rules from classical texts)

Usage:
    python -m backend.deep_matrix.train_models --full
    python -m backend.deep_matrix.train_models --vedastro-only
    python -m backend.deep_matrix.train_models --pvr-only
"""

import os
import sys
import json
import logging
import argparse
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path
import numpy as np

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ML imports
try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False
    logger.warning("XGBoost not installed. Install with: pip install xgboost")

try:
    from sklearn.model_selection import train_test_split
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False
    logger.warning("scikit-learn not installed. Install with: pip install scikit-learn")

# Local imports
from backend.deep_matrix.pattern_discovery import PatternDiscoveryEngine, ModelConfig
from backend.deep_matrix.vedastro_dataset import VedAstroDataLoader, TrainingPair
from backend.pvr_case_studies import CASE_STUDIES, EVENT_INDICATOR_PATTERNS, DASHA_REASONING_FRAMEWORK


class PVRCaseStudyLoader:
    """
    Loads and converts PVR case studies to training format.

    Extracts:
    - Event types with dasha correlations
    - Reasoning patterns for model validation
    - Key principles for rule-based augmentation
    """

    # Event type mappings from case study descriptions
    EVENT_KEYWORDS = {
        "career": ["job", "career", "unemploy", "technology", "work", "profession", "business"],
        "marriage": ["marriage", "spouse", "wedding", "matrimony", "marry"],
        "divorce": ["divorce", "separation", "split", "quarrel"],
        "travel": ["travel", "foreign", "usa", "abroad", "immigration"],
        "education": ["education", "study", "learn", "degree", "school"],
        "health": ["health", "illness", "disease", "surgery", "hospital"],
        "wealth": ["wealth", "money", "financial", "income", "gains", "losses"],
        "spiritual": ["spiritual", "religious", "pray", "meditation"],
    }

    def __init__(self):
        """Initialize the PVR case study loader."""
        self.case_studies = CASE_STUDIES
        self.event_patterns = EVENT_INDICATOR_PATTERNS
        self.dasha_framework = DASHA_REASONING_FRAMEWORK

    def extract_training_data(self) -> List[Dict]:
        """
        Extract training data from PVR case studies.

        Returns:
            List of training records with:
            - birth_data: Birth details if available
            - event_type: Classified event type
            - event_year: Year of event
            - dasha_info: Dasha at event time
            - reasoning: PVR's reasoning (for validation)
            - outcome_score: Success/failure score (0-1)
        """
        training_data = []

        for case in self.case_studies:
            case_id = case.get("id", "unknown")
            birth = case.get("birth", {})
            events = case.get("events", [])

            for event in events:
                # Extract event details
                event_desc = event.get("event", "").lower()
                event_year = event.get("year")
                event_dasha = event.get("dasha", "")
                reasoning = event.get("reasoning", [])

                # Classify event type
                event_type = self._classify_event(event_desc)

                # Determine outcome score based on event description
                outcome_score = self._score_outcome(event_desc, event_type)

                # Extract dasha components
                dasha_info = self._parse_dasha(event_dasha)

                training_record = {
                    "case_id": case_id,
                    "birth_data": birth,
                    "event_type": event_type,
                    "event_year": event_year,
                    "event_description": event_desc,
                    "dasha_info": dasha_info,
                    "reasoning": reasoning,
                    "outcome_score": outcome_score,
                    "source": case.get("source", "")
                }

                training_data.append(training_record)

        logger.info(f"Extracted {len(training_data)} training records from PVR case studies")
        return training_data

    def _classify_event(self, description: str) -> str:
        """Classify event type based on description keywords."""
        description = description.lower()

        for event_type, keywords in self.EVENT_KEYWORDS.items():
            if any(kw in description for kw in keywords):
                return event_type

        return "general"

    def _score_outcome(self, description: str, event_type: str) -> float:
        """
        Score the outcome based on event description.

        Positive outcomes -> 0.7-1.0
        Neutral outcomes -> 0.4-0.6
        Negative outcomes -> 0.0-0.3
        """
        description = description.lower()

        # Positive indicators
        positive = ["success", "got", "achieved", "promotion", "marriage", "happiness",
                   "gains", "opportunity", "recognition", "authority"]
        # Negative indicators
        negative = ["unemployed", "loss", "divorce", "illness", "problem",
                   "devastat", "setback", "failure", "quarrel"]

        pos_count = sum(1 for p in positive if p in description)
        neg_count = sum(1 for n in negative if n in description)

        if pos_count > neg_count:
            return 0.7 + (0.3 * min(pos_count, 3) / 3)
        elif neg_count > pos_count:
            return 0.3 - (0.3 * min(neg_count, 3) / 3)
        else:
            return 0.5

    def _parse_dasha(self, dasha_str: str) -> Dict:
        """Parse dasha string into components."""
        planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter",
                  "Venus", "Saturn", "Rahu", "Ketu"]

        result = {
            "maha_dasha": None,
            "antar_dasha": None,
            "pratyantar_dasha": None,
            "raw": dasha_str
        }

        if not dasha_str:
            return result

        # Parse patterns like "Jupiter Mahadasha, Saturn Antardasha"
        # or "Ra-Ra-Mo" format
        dasha_upper = dasha_str.replace(" ", "")

        for planet in planets:
            if planet in dasha_str:
                if "Mahadasha" in dasha_str or "Maha" in dasha_str:
                    result["maha_dasha"] = planet
                if "Antardasha" in dasha_str or "Antar" in dasha_str:
                    if result["antar_dasha"] is None:
                        result["antar_dasha"] = planet
                if "Pratyantardasha" in dasha_str or "Pratyantar" in dasha_str:
                    result["pratyantar_dasha"] = planet

        # Handle short format like "Ra-Ra-Mo"
        if "-" in dasha_str:
            parts = dasha_str.replace(" ", "").split("-")
            planet_map = {"Su": "Sun", "Mo": "Moon", "Ma": "Mars", "Me": "Mercury",
                         "Ju": "Jupiter", "Ve": "Venus", "Sa": "Saturn",
                         "Ra": "Rahu", "Ke": "Ketu"}
            if len(parts) >= 1:
                result["maha_dasha"] = planet_map.get(parts[0][:2], parts[0])
            if len(parts) >= 2:
                result["antar_dasha"] = planet_map.get(parts[1][:2], parts[1])
            if len(parts) >= 3:
                result["pratyantar_dasha"] = planet_map.get(parts[2][:2], parts[2])

        return result

    def extract_dasha_patterns(self) -> Dict[str, List[Dict]]:
        """
        Extract dasha-event patterns from EVENT_INDICATOR_PATTERNS.

        Returns patterns grouped by event type.
        """
        patterns = {}

        for event_type, event_data in self.event_patterns.items():
            patterns[event_type] = []

            # Extract primary houses
            primary_houses = event_data.get("primary_houses", [])
            secondary_houses = event_data.get("secondary_houses", [])

            # Extract planet indicators
            planet_indicators = event_data.get("planet_indicators", {})

            # Extract PVR principles
            pvr_principles = event_data.get("pvr_principles", [])

            patterns[event_type].append({
                "primary_houses": primary_houses,
                "secondary_houses": secondary_houses,
                "planet_indicators": planet_indicators,
                "principles": pvr_principles,
                "confidence": 0.8  # High confidence for PVR-derived patterns
            })

        return patterns


class ExtractedKnowledgeLoader:
    """
    Loads extracted knowledge rules for training augmentation.

    Uses:
    - 16K+ rules from classical texts
    - House signification rules
    - Timing rules
    - Yoga rules
    """

    def __init__(self, knowledge_dir: str = None):
        """Initialize the knowledge loader."""
        if knowledge_dir is None:
            knowledge_dir = os.path.join(
                os.path.dirname(__file__),
                "..",
                "extracted_knowledge"
            )
        self.knowledge_dir = Path(knowledge_dir)
        self.rules = []

    def load_rules(self) -> List[Dict]:
        """Load extracted rules from JSON files."""
        rules_file = self.knowledge_dir / "extracted_rules.json"

        if rules_file.exists():
            try:
                with open(rules_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                if isinstance(data, list):
                    self.rules = data
                elif isinstance(data, dict):
                    # Flatten if grouped by category
                    for category, rules in data.items():
                        if isinstance(rules, list):
                            for rule in rules:
                                rule["category"] = category
                                self.rules.append(rule)

                logger.info(f"Loaded {len(self.rules)} rules from extracted_rules.json")
            except Exception as e:
                logger.error(f"Error loading rules: {e}")

        return self.rules

    def get_rules_for_event(self, event_type: str) -> List[Dict]:
        """Get rules relevant to a specific event type."""
        event_keywords = {
            "career": ["10th", "career", "profession", "work", "saturn", "sun"],
            "marriage": ["7th", "marriage", "venus", "spouse", "relationship"],
            "wealth": ["2nd", "11th", "wealth", "money", "jupiter"],
            "health": ["6th", "8th", "health", "disease", "mars"],
        }

        keywords = event_keywords.get(event_type, [])
        relevant = []

        for rule in self.rules:
            rule_text = str(rule.get("text", "")).lower()
            if any(kw in rule_text for kw in keywords):
                relevant.append(rule)

        return relevant


class DeepMatrixTrainer:
    """
    Main training orchestrator for Deep Matrix ML models.

    Combines all data sources and trains multi-task models.
    """

    def __init__(self, output_dir: str = None):
        """Initialize the trainer."""
        if output_dir is None:
            output_dir = os.path.join(os.path.dirname(__file__), "models")
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize data loaders
        self.vedastro_loader = VedAstroDataLoader()
        self.pvr_loader = PVRCaseStudyLoader()
        self.knowledge_loader = ExtractedKnowledgeLoader()

        # Initialize pattern discovery engine
        self.config = ModelConfig(
            n_estimators=500,
            max_depth=6,
            learning_rate=0.05,
            min_child_weight=5,
            tasks=["marriage_outcome", "career_outcome", "overall_outcome"]
        )
        self.engine = PatternDiscoveryEngine(config=self.config)

        # Feature extractor
        self.feature_extractor = None

    def _init_feature_extractor(self):
        """Initialize the Deep Matrix feature extractor."""
        try:
            from backend.deep_matrix.feature_extractor import DeepMatrixExtractor
            self.feature_extractor = DeepMatrixExtractor()
            logger.info(f"Feature extractor initialized: {self.feature_extractor.expected_dimension} features")
        except ImportError as e:
            logger.error(f"Cannot import feature extractor: {e}")
            self.feature_extractor = None

    def prepare_vedastro_data(self, limit: int = None) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Prepare training data from VedAstro dataset.

        Returns:
            features: numpy array of shape (n_samples, n_features)
            labels: numpy array of shape (n_samples,)
            feature_names: list of feature names
        """
        logger.info("Loading VedAstro dataset...")

        try:
            # Load birth data and marriage outcomes
            birth_data = self.vedastro_loader.load_birth_data(limit=limit)
            marriage_data = self.vedastro_loader.load_marriage_data()

            logger.info(f"Loaded {len(birth_data)} birth records, {len(marriage_data)} marriage records")

            # Create training pairs
            training_pairs = self.vedastro_loader.create_training_pairs()
            logger.info(f"Created {len(training_pairs)} training pairs")

            if not training_pairs:
                logger.warning("No training pairs created from VedAstro")
                return np.array([]), np.array([]), []

            # Extract features
            if self.feature_extractor is None:
                self._init_feature_extractor()

            features_list = []
            labels_list = []

            for pair in training_pairs:
                try:
                    # Compute chart from birth data
                    from backend.chart_service import compute_chart
                    chart_input = pair.person.to_chart_input()
                    chart_data = compute_chart(
                        dob=chart_input["dob"],
                        tob=chart_input["tob"],
                        pob=chart_input["pob"],
                        ayanamsha="Lahiri"
                    )

                    # Extract features
                    if self.feature_extractor:
                        feature_vec = self.feature_extractor.extract(chart_data)
                        # full_vector is a property, not a method
                        if hasattr(feature_vec, 'full_vector'):
                            features = feature_vec.full_vector
                        else:
                            features = np.array(feature_vec) if not isinstance(feature_vec, np.ndarray) else feature_vec

                        features_list.append(features)
                        labels_list.append(pair.event.outcome_score)

                except Exception as e:
                    logger.debug(f"Error processing pair: {e}")
                    continue

            if features_list:
                features = np.array(features_list)
                labels = np.array(labels_list)

                # Get feature names from schema
                from backend.deep_matrix.feature_schema import FeatureSchema
                schema = FeatureSchema()
                feature_names = schema.feature_names if len(schema.feature_names) >= features.shape[1] else \
                               [f"feature_{i}" for i in range(features.shape[1])]

                logger.info(f"Prepared {len(features)} samples with {features.shape[1]} features")
                return features, labels, feature_names
            else:
                return np.array([]), np.array([]), []

        except Exception as e:
            logger.error(f"Error preparing VedAstro data: {e}")
            return np.array([]), np.array([]), []

    def prepare_pvr_data(self) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Prepare training data from PVR case studies.

        Uses dasha-event correlations with synthetic feature generation.
        """
        logger.info("Loading PVR case studies...")

        pvr_data = self.pvr_loader.extract_training_data()
        logger.info(f"Extracted {len(pvr_data)} records from PVR case studies")

        # PVR data is limited but high quality
        # We can use dasha patterns to create synthetic training data
        dasha_patterns = self.pvr_loader.extract_dasha_patterns()

        features_list = []
        labels_list = []

        for record in pvr_data:
            if record.get("birth_data", {}).get("date"):
                try:
                    # Try to compute chart if birth data available
                    birth = record["birth_data"]
                    # Parse date - handle various formats
                    # This is simplified; full implementation would handle all date formats
                    if self.feature_extractor is None:
                        self._init_feature_extractor()

                    # Create synthetic features based on dasha info
                    dasha_info = record.get("dasha_info", {})
                    features = self._create_dasha_features(dasha_info, record["event_type"])

                    if features is not None:
                        features_list.append(features)
                        labels_list.append(record["outcome_score"])

                except Exception as e:
                    logger.debug(f"Error processing PVR record: {e}")
                    continue

        if features_list:
            # Pad features to match expected dimension
            expected_dim = self.feature_extractor.expected_dimension if self.feature_extractor else 2583
            padded_features = []
            for f in features_list:
                if len(f) < expected_dim:
                    padded = np.zeros(expected_dim)
                    padded[:len(f)] = f
                    padded_features.append(padded)
                else:
                    padded_features.append(f[:expected_dim])

            features = np.array(padded_features)
            labels = np.array(labels_list)
            feature_names = [f"feature_{i}" for i in range(features.shape[1])]

            logger.info(f"Prepared {len(features)} PVR samples")
            return features, labels, feature_names

        return np.array([]), np.array([]), []

    def _create_dasha_features(self, dasha_info: Dict, event_type: str) -> Optional[np.ndarray]:
        """
        Create synthetic features from dasha information.

        This is used when full chart data is not available.
        """
        planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter",
                  "Venus", "Saturn", "Rahu", "Ketu"]

        # Create dasha feature vector (100 features for dasha block)
        features = np.zeros(100)

        # Mahadasha encoding (planets 0-8)
        maha = dasha_info.get("maha_dasha")
        if maha and maha in planets:
            features[planets.index(maha)] = 1.0

        # Antardasha encoding (planets 9-17)
        antar = dasha_info.get("antar_dasha")
        if antar and antar in planets:
            features[9 + planets.index(antar)] = 1.0

        # Pratyantar encoding (planets 18-26)
        prat = dasha_info.get("pratyantar_dasha")
        if prat and prat in planets:
            features[18 + planets.index(prat)] = 1.0

        # Event type encoding (27-35)
        event_types = ["career", "marriage", "divorce", "travel", "education",
                      "health", "wealth", "spiritual", "general"]
        if event_type in event_types:
            features[27 + event_types.index(event_type)] = 1.0

        # Dasha-event correlation features (36-99)
        # These encode known correlations from PVR's teachings
        correlations = {
            ("Saturn", "career"): 0.8,
            ("Jupiter", "education"): 0.9,
            ("Venus", "marriage"): 0.9,
            ("Mars", "divorce"): 0.7,
            ("Rahu", "travel"): 0.8,
            ("Ketu", "spiritual"): 0.85,
            ("Mercury", "career"): 0.75,
            ("Moon", "health"): 0.7,
        }

        idx = 36
        for (planet, evt), corr in correlations.items():
            if maha == planet and event_type == evt:
                features[idx] = corr
            if antar == planet and event_type == evt:
                features[idx + 1] = corr * 0.8
            idx += 2

        return features

    def train_full_model(
        self,
        vedastro_limit: int = None,
        include_pvr: bool = True,
        include_knowledge: bool = True
    ) -> Dict[str, Any]:
        """
        Train the full Deep Matrix model using all data sources.

        Args:
            vedastro_limit: Limit VedAstro records (None for all)
            include_pvr: Include PVR case studies
            include_knowledge: Include extracted knowledge rules

        Returns:
            Training results dictionary
        """
        logger.info("=" * 60)
        logger.info("Starting Deep Matrix Model Training")
        logger.info("=" * 60)

        all_features = []
        all_labels = []
        feature_names = []

        # 1. Load VedAstro data
        logger.info("\n[1/3] Loading VedAstro dataset...")
        v_features, v_labels, v_names = self.prepare_vedastro_data(limit=vedastro_limit)
        if len(v_features) > 0:
            all_features.append(v_features)
            all_labels.append(v_labels)
            feature_names = v_names
            logger.info(f"  VedAstro: {len(v_features)} samples")

        # 2. Load PVR data
        if include_pvr:
            logger.info("\n[2/3] Loading PVR case studies...")
            p_features, p_labels, p_names = self.prepare_pvr_data()
            if len(p_features) > 0:
                # Ensure same feature dimension
                if len(all_features) > 0 and p_features.shape[1] != all_features[0].shape[1]:
                    # Resize PVR features to match
                    target_dim = all_features[0].shape[1]
                    if p_features.shape[1] < target_dim:
                        padded = np.zeros((len(p_features), target_dim))
                        padded[:, :p_features.shape[1]] = p_features
                        p_features = padded
                    else:
                        p_features = p_features[:, :target_dim]

                all_features.append(p_features)
                all_labels.append(p_labels)
                logger.info(f"  PVR: {len(p_features)} samples")

        # 3. Load knowledge rules for augmentation
        if include_knowledge:
            logger.info("\n[3/3] Loading extracted knowledge rules...")
            rules = self.knowledge_loader.load_rules()
            logger.info(f"  Knowledge: {len(rules)} rules loaded for validation")

        # Combine all data
        if len(all_features) == 0:
            logger.error("No training data available!")
            return {"success": False, "error": "No training data"}

        features = np.vstack(all_features)
        labels = np.concatenate(all_labels)

        logger.info(f"\nTotal training data: {len(features)} samples, {features.shape[1]} features")

        # Check for required libraries
        if not HAS_XGBOOST or not HAS_SKLEARN:
            logger.error("XGBoost and scikit-learn required for training")
            return {"success": False, "error": "Missing ML libraries"}

        # Preprocess and train
        logger.info("\nPreprocessing data...")
        X_train, X_val, y_train, y_val, w_train, w_val = self.engine.preprocess_data(
            features, labels, feature_names=feature_names
        )

        logger.info(f"Train set: {len(X_train)}, Validation set: {len(X_val)}")

        # Train model
        logger.info("\nTraining XGBoost model...")
        result = self.engine.train_model(
            X_train, y_train, X_val, y_val,
            w_train=w_train,
            task_name="marriage_outcome"
        )

        logger.info(f"\nTraining Results:")
        logger.info(f"  Train RMSE: {result.train_rmse:.4f}")
        logger.info(f"  Val RMSE: {result.val_rmse:.4f}")
        logger.info(f"  Train R2: {result.train_r2:.4f}")
        logger.info(f"  Val R2: {result.val_r2:.4f}")

        # Top features
        logger.info(f"\nTop 10 Important Features:")
        for fname, importance in result.top_features[:10]:
            logger.info(f"  {fname}: {importance:.4f}")

        # Save model
        model_path = self.output_dir / f"deep_matrix_model_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        self.engine.models["marriage_outcome"].save_model(str(model_path))
        logger.info(f"\nModel saved to: {model_path}")

        # Save training metadata
        metadata = {
            "trained_at": datetime.now().isoformat(),
            "samples": len(features),
            "features": features.shape[1],
            "train_rmse": result.train_rmse,
            "val_rmse": result.val_rmse,
            "train_r2": result.train_r2,
            "val_r2": result.val_r2,
            "top_features": result.top_features[:20],
            "data_sources": {
                "vedastro": len(v_features) if len(v_features) > 0 else 0,
                "pvr": len(p_features) if include_pvr and len(p_features) > 0 else 0,
                "knowledge_rules": len(rules) if include_knowledge else 0
            }
        }

        metadata_path = self.output_dir / "training_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2, default=str)

        logger.info(f"Metadata saved to: {metadata_path}")
        logger.info("\n" + "=" * 60)
        logger.info("Training Complete!")
        logger.info("=" * 60)

        return {
            "success": True,
            "model_path": str(model_path),
            "metadata": metadata,
            "result": result
        }

    def train_pvr_only(self) -> Dict[str, Any]:
        """Train using only PVR case studies."""
        return self.train_full_model(vedastro_limit=0, include_pvr=True, include_knowledge=True)

    def train_vedastro_only(self, limit: int = None) -> Dict[str, Any]:
        """Train using only VedAstro dataset."""
        return self.train_full_model(vedastro_limit=limit, include_pvr=False, include_knowledge=False)


def main():
    """Main entry point for training."""
    parser = argparse.ArgumentParser(description="Train Deep Matrix ML models")
    parser.add_argument("--full", action="store_true", help="Train with all data sources")
    parser.add_argument("--vedastro-only", action="store_true", help="Train with VedAstro only")
    parser.add_argument("--pvr-only", action="store_true", help="Train with PVR case studies only")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of VedAstro records")
    parser.add_argument("--output-dir", type=str, default=None, help="Output directory for models")

    args = parser.parse_args()

    trainer = DeepMatrixTrainer(output_dir=args.output_dir)

    if args.vedastro_only:
        result = trainer.train_vedastro_only(limit=args.limit)
    elif args.pvr_only:
        result = trainer.train_pvr_only()
    else:
        # Default: full training
        result = trainer.train_full_model(vedastro_limit=args.limit)

    if result["success"]:
        print(f"\nModel saved to: {result['model_path']}")
        print(f"Validation RMSE: {result['metadata']['val_rmse']:.4f}")
        print(f"Validation R2: {result['metadata']['val_r2']:.4f}")
    else:
        print(f"\nTraining failed: {result.get('error', 'Unknown error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
