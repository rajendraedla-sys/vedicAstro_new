-- Deep Matrix Database Schema
-- Phase 2: Outcome Data Collection
--
-- Tables for storing life events and ML training labels

-- Enable UUID extension if not exists
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- Life Events Table
-- ============================================
-- Stores detailed life events with outcomes for ML training

CREATE TABLE IF NOT EXISTS detailed_life_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    chart_id UUID NOT NULL REFERENCES birth_data(id) ON DELETE CASCADE,

    -- Event classification
    category VARCHAR(50) NOT NULL DEFAULT 'other',
    subtype VARCHAR(100) NOT NULL DEFAULT 'other',
    title VARCHAR(255) NOT NULL,
    description TEXT,

    -- Event timing
    event_date DATE NOT NULL,
    date_certainty VARCHAR(20) NOT NULL DEFAULT 'approximate',
    duration_days INTEGER,

    -- Outcome scoring
    outcome VARCHAR(50) NOT NULL DEFAULT 'neutral',
    outcome_score FLOAT NOT NULL DEFAULT 0.5,
    impact_score FLOAT NOT NULL DEFAULT 0.5,

    -- Astrological context at event time
    mahadasha_lord VARCHAR(20),
    antardasha_lord VARCHAR(20),
    pratyantardasha_lord VARCHAR(20),

    -- Feature vector (stored as binary/JSONB for efficiency)
    feature_vector BYTEA,  -- Serialized numpy array
    feature_vector_json JSONB,  -- Alternative JSON storage
    feature_version VARCHAR(20) NOT NULL DEFAULT '2.0.0',

    -- Metadata
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    verified BOOLEAN DEFAULT FALSE,
    verified_by UUID REFERENCES users(id),
    verified_at TIMESTAMP WITH TIME ZONE,
    source VARCHAR(50) DEFAULT 'user_input',

    -- Additional context
    notes TEXT,
    related_events UUID[],
    tags TEXT[],

    -- Constraints
    CONSTRAINT valid_category CHECK (category IN (
        'career', 'relationship', 'health', 'finance',
        'education', 'family', 'spiritual', 'travel', 'legal', 'other'
    )),
    CONSTRAINT valid_outcome CHECK (outcome IN (
        'highly_positive', 'positive', 'neutral', 'negative', 'highly_negative'
    )),
    CONSTRAINT valid_certainty CHECK (date_certainty IN (
        'exact', 'approximate', 'month', 'year'
    )),
    CONSTRAINT valid_scores CHECK (
        outcome_score >= 0 AND outcome_score <= 1 AND
        impact_score >= 0 AND impact_score <= 1
    )
);

-- Indexes for efficient querying
CREATE INDEX idx_events_user ON detailed_life_events(user_id);
CREATE INDEX idx_events_chart ON detailed_life_events(chart_id);
CREATE INDEX idx_events_category ON detailed_life_events(category);
CREATE INDEX idx_events_date ON detailed_life_events(event_date);
CREATE INDEX idx_events_outcome ON detailed_life_events(outcome);
CREATE INDEX idx_events_dasha ON detailed_life_events(mahadasha_lord, antardasha_lord);
CREATE INDEX idx_events_verified ON detailed_life_events(verified) WHERE verified = TRUE;

-- ============================================
-- ML Training Labels Table
-- ============================================
-- Derived labels optimized for ML model training

CREATE TABLE IF NOT EXISTS ml_training_labels (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_id UUID NOT NULL REFERENCES detailed_life_events(id) ON DELETE CASCADE,
    chart_id UUID NOT NULL,

    -- Feature data (compressed binary)
    feature_vector BYTEA NOT NULL,
    feature_version VARCHAR(20) NOT NULL DEFAULT '2.0.0',
    feature_dim INTEGER NOT NULL DEFAULT 2404,

    -- Classification labels
    category_label INTEGER NOT NULL,
    outcome_label FLOAT NOT NULL,

    -- Multi-task labels (NULL if not applicable)
    career_positive FLOAT,
    relationship_positive FLOAT,
    health_concern FLOAT,
    finance_positive FLOAT,

    -- Timing labels
    event_year INTEGER NOT NULL,
    event_month INTEGER NOT NULL,
    age_at_event FLOAT NOT NULL,

    -- Dasha context
    mahadasha_idx INTEGER NOT NULL,
    antardasha_idx INTEGER NOT NULL,

    -- Sample weights
    certainty_weight FLOAT NOT NULL DEFAULT 1.0,
    verification_weight FLOAT NOT NULL DEFAULT 0.5,
    combined_weight FLOAT GENERATED ALWAYS AS (certainty_weight * verification_weight) STORED,

    -- Metadata
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,

    -- Constraints
    CONSTRAINT valid_labels CHECK (
        outcome_label >= 0 AND outcome_label <= 1 AND
        certainty_weight >= 0 AND certainty_weight <= 1 AND
        verification_weight >= 0 AND verification_weight <= 1
    )
);

-- Indexes for ML data retrieval
CREATE INDEX idx_ml_labels_category ON ml_training_labels(category_label);
CREATE INDEX idx_ml_labels_version ON ml_training_labels(feature_version);
CREATE INDEX idx_ml_labels_weight ON ml_training_labels(combined_weight DESC);
CREATE INDEX idx_ml_labels_dasha ON ml_training_labels(mahadasha_idx, antardasha_idx);

-- ============================================
-- Event Categories Reference Table
-- ============================================

CREATE TABLE IF NOT EXISTS event_categories (
    id SERIAL PRIMARY KEY,
    category VARCHAR(50) UNIQUE NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    description TEXT,
    subtypes JSONB NOT NULL DEFAULT '[]',
    outcome_hints JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Insert default categories
INSERT INTO event_categories (category, display_name, description, subtypes, outcome_hints) VALUES
('career', 'Career', 'Job, business, and professional events',
 '["new_job", "promotion", "job_loss", "business_start", "business_closure", "major_project", "recognition", "career_change", "retirement", "partnership"]',
 '{"highly_positive": "Major promotion, dream job", "positive": "Good progress", "neutral": "Routine change", "negative": "Setback", "highly_negative": "Job loss"}'),

('relationship', 'Relationship', 'Marriage, partnership, and romantic events',
 '["marriage", "engagement", "divorce", "separation", "new_relationship", "breakup", "reconciliation", "meeting_spouse", "romantic_milestone"]',
 '{"highly_positive": "Marriage, soulmate", "positive": "Deepening relationship", "neutral": "Changes", "negative": "Conflicts", "highly_negative": "Divorce"}'),

('health', 'Health', 'Physical and mental health events',
 '["illness_onset", "surgery", "recovery", "accident", "diagnosis", "chronic_condition", "mental_health", "hospitalization", "treatment_start", "remission"]',
 '{"highly_positive": "Full recovery", "positive": "Improving", "neutral": "Stable", "negative": "Declining", "highly_negative": "Serious illness"}'),

('finance', 'Finance', 'Money, investments, and property events',
 '["major_gain", "major_loss", "inheritance", "investment", "property_purchase", "property_sale", "debt", "loan", "windfall", "bankruptcy"]',
 '{"highly_positive": "Major gain", "positive": "Good returns", "neutral": "Stable", "negative": "Losses", "highly_negative": "Bankruptcy"}'),

('education', 'Education', 'Academic and learning events',
 '["degree_start", "degree_completion", "certification", "exam_pass", "exam_fail", "scholarship", "study_abroad", "course_completion"]',
 '{}'),

('family', 'Family', 'Family-related events',
 '["child_birth", "adoption", "parent_death", "sibling_event", "family_reunion", "family_conflict", "elder_care"]',
 '{}'),

('spiritual', 'Spiritual', 'Spiritual and religious events',
 '["initiation", "pilgrimage", "retreat", "teacher_meeting", "awakening", "practice_start"]',
 '{}'),

('travel', 'Travel', 'Travel and relocation events',
 '["relocation", "immigration", "foreign_travel", "return_home", "long_journey"]',
 '{}'),

('legal', 'Legal', 'Legal and contractual events',
 '["lawsuit_filed", "lawsuit_won", "lawsuit_lost", "contract_signed", "legal_settlement", "arrest"]',
 '{}'),

('other', 'Other', 'Other significant life events',
 '["other_positive", "other_negative", "other_neutral"]',
 '{}')

ON CONFLICT (category) DO NOTHING;

-- ============================================
-- Training Batch Table
-- ============================================
-- Track ML training runs

CREATE TABLE IF NOT EXISTS ml_training_batches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255),
    description TEXT,

    -- Data info
    feature_version VARCHAR(20) NOT NULL,
    total_samples INTEGER NOT NULL,
    category_distribution JSONB,

    -- Training config
    model_type VARCHAR(50),
    hyperparameters JSONB,

    -- Results
    training_metrics JSONB,
    validation_metrics JSONB,

    -- Status
    status VARCHAR(50) DEFAULT 'pending',
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- Utility Functions
-- ============================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for events table
CREATE TRIGGER update_events_updated_at
    BEFORE UPDATE ON detailed_life_events
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Function to get event statistics
CREATE OR REPLACE FUNCTION get_event_statistics(p_user_id UUID DEFAULT NULL)
RETURNS TABLE (
    total_events BIGINT,
    verified_events BIGINT,
    category VARCHAR,
    category_count BIGINT,
    avg_outcome FLOAT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        COUNT(*)::BIGINT as total_events,
        COUNT(*) FILTER (WHERE verified)::BIGINT as verified_events,
        e.category,
        COUNT(*)::BIGINT as category_count,
        AVG(outcome_score) as avg_outcome
    FROM detailed_life_events e
    WHERE p_user_id IS NULL OR e.user_id = p_user_id
    GROUP BY e.category;
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- Views for Analysis
-- ============================================

-- Training data view
CREATE OR REPLACE VIEW v_training_data AS
SELECT
    ml.id,
    ml.feature_vector,
    ml.feature_version,
    ml.category_label,
    ml.outcome_label,
    ml.combined_weight,
    e.category,
    e.subtype,
    e.event_date,
    e.mahadasha_lord,
    e.antardasha_lord
FROM ml_training_labels ml
JOIN detailed_life_events e ON ml.event_id = e.id
WHERE e.verified = TRUE OR ml.certainty_weight >= 0.7;

-- Dasha-outcome analysis view
CREATE OR REPLACE VIEW v_dasha_outcomes AS
SELECT
    mahadasha_lord,
    antardasha_lord,
    category,
    COUNT(*) as event_count,
    AVG(outcome_score) as avg_outcome,
    STDDEV(outcome_score) as outcome_stddev
FROM detailed_life_events
GROUP BY mahadasha_lord, antardasha_lord, category
HAVING COUNT(*) >= 3;

-- ============================================
-- Grants (adjust as needed)
-- ============================================
-- GRANT SELECT, INSERT, UPDATE, DELETE ON detailed_life_events TO app_user;
-- GRANT SELECT, INSERT ON ml_training_labels TO app_user;
-- GRANT SELECT ON event_categories TO app_user;
