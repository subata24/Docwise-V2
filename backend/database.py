
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./docwise.db"
)

engine_options = {
    "pool_pre_ping": True,
}

if DATABASE_URL.startswith(("postgresql://", "postgresql+psycopg2://")):
    engine_options.update({
        "pool_recycle": 300,
        "pool_size": 5,
        "max_overflow": 2,
    })

engine = create_engine(DATABASE_URL, **engine_options)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
