import os
import asyncpg
import psycopg2
from psycopg2.extras import RealDictCursor
from pathlib import Path

# Load .env from project root if DATABASE_URL not set
if not os.environ.get("DATABASE_URL"):
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip())

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://jyotishai:jyotishai_local_dev@localhost:5432/jyotishai")

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

async def get_async_pool():
    return await asyncpg.create_pool(DATABASE_URL)

_pool = None

async def get_pool():
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(DATABASE_URL)
        # Ensure feedback table exists
        async with _pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS prediction_feedback (
                    id SERIAL PRIMARY KEY,
                    chart_id TEXT NOT NULL,
                    session_id TEXT,
                    dob TEXT,
                    lagna TEXT,
                    domain TEXT NOT NULL,
                    period_md TEXT,
                    period_ad TEXT,
                    period_start TEXT,
                    period_end TEXT,
                    star_rating INT,
                    prediction_text TEXT,
                    accuracy TEXT NOT NULL,
                    user_note TEXT,
                    what_actually_happened TEXT,
                    dasha_combination TEXT,
                    houses_activated JSONB,
                    rules_used JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_fb_chart ON prediction_feedback(chart_id)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_fb_dasha ON prediction_feedback(dasha_combination)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_fb_accuracy ON prediction_feedback(accuracy)")

            # Report cache table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS generated_reports (
                    id SERIAL PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    chart_hash TEXT NOT NULL,
                    report_text TEXT,
                    extraction_text TEXT,
                    metadata JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_reports_session ON generated_reports(session_id)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_reports_hash ON generated_reports(chart_hash, report_type)")

            # User profiles table (simple auth)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS user_profiles (
                    id SERIAL PRIMARY KEY,
                    email TEXT UNIQUE,
                    phone TEXT,
                    display_name TEXT,
                    session_ids TEXT[] DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT NOW(),
                    last_login TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS btr_sessions (
                    id SERIAL PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    stated_time TEXT,
                    rectified_time TEXT,
                    shift_minutes INTEGER DEFAULT 0,
                    confidence FLOAT DEFAULT 0.0,
                    status TEXT DEFAULT 'pending',
                    is_rectified BOOLEAN DEFAULT FALSE,
                    data_quality TEXT DEFAULT 'unverified',
                    events JSONB DEFAULT '[]',
                    transition_map JSONB DEFAULT '{}',
                    recomputed_chart JSONB DEFAULT NULL,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_btr_session ON btr_sessions(session_id)
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS rule_analysis (
                    id SERIAL PRIMARY KEY,
                    run_id TEXT NOT NULL,
                    started_at TIMESTAMP NOT NULL,
                    completed_at TIMESTAMP,
                    status TEXT DEFAULT 'pending',
                    feedback_count INT DEFAULT 0,
                    rules_analyzed INT DEFAULT 0,
                    conflicts_found INT DEFAULT 0,
                    hypotheses_generated INT DEFAULT 0,
                    improvements_proposed INT DEFAULT 0,
                    conditional_accuracies JSONB,
                    reliability_scores JSONB,
                    conflicts JSONB,
                    hypotheses JSONB,
                    improvements JSONB,
                    rule_weights JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)

            # Core application tables (referenced by main.py)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    session_id TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS birth_data (
                    id SERIAL PRIMARY KEY,
                    user_id INT REFERENCES users(id),
                    session_id TEXT,
                    dob TEXT, tob TEXT, pob TEXT,
                    gender TEXT,
                    ayanamsha TEXT DEFAULT 'Lahiri',
                    source_reliability TEXT,
                    latitude FLOAT, longitude FLOAT, timezone TEXT,
                    chart_digest JSONB,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_bd_session ON birth_data(session_id)")
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS observable_profiles (
                    id SERIAL PRIMARY KEY,
                    user_id INT UNIQUE,
                    observable_data JSONB DEFAULT '{}',
                    career_function TEXT,
                    industry TEXT,
                    family_descriptors JSONB,
                    health_markers JSONB,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS trust_scores (
                    id SERIAL PRIMARY KEY,
                    user_id INT,
                    session_id TEXT,
                    score INT DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS predictions (
                    id SERIAL PRIMARY KEY,
                    session_id TEXT,
                    chart_id TEXT,
                    prediction_type TEXT,
                    prediction_data JSONB,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS timeline_events (
                    id SERIAL PRIMARY KEY,
                    user_id INT,
                    session_id TEXT,
                    event_type TEXT,
                    event_date TEXT,
                    event_data JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS family_charts (
                    id SERIAL PRIMARY KEY,
                    user_id INT,
                    session_id TEXT,
                    relation TEXT,
                    chart_data JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
    return _pool

async def fetch_one(query: str, *args):
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(query, *args)
        return dict(row) if row else None

async def fetch_all(query: str, *args):
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(query, *args)
        return [dict(r) for r in rows]

async def execute(query: str, *args):
    pool = await get_pool()
    async with pool.acquire() as conn:
        return await conn.execute(query, *args)

async def execute_returning(query: str, *args):
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(query, *args)
        return dict(row) if row else None
