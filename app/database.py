from sqlalchemy import create_engine, text
from app.config import DATABASE_URL
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
def init_db():
    with engine.begin() as conn:
        conn.execute(text('''CREATE TABLE IF NOT EXISTS predictions (
            id SERIAL PRIMARY KEY, user_id VARCHAR(100) NOT NULL, features JSONB NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'queued', churn_probability DOUBLE PRECISION,
            risk_level VARCHAR(20), model_version VARCHAR(100), error TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), completed_at TIMESTAMPTZ)'''))
        conn.execute(text('''CREATE TABLE IF NOT EXISTS etl_runs (
            id SERIAL PRIMARY KEY, rows_processed INTEGER NOT NULL,
            high_risk_count INTEGER NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW())'''))
