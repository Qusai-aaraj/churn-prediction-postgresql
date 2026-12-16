import os
from pathlib import Path
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parent.parent
engine = create_engine(os.getenv(
    "DATABASE_URL", "postgresql+psycopg://churn:churn@localhost:5432/churn"))


def sql(name):
    return (ROOT / "sql" / name).read_text(encoding="utf-8")
