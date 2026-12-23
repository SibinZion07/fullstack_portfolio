import os
import tempfile
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

_CA_CERT_FILE: str | None = None


def _ensure_aiven_ca_file() -> str | None:
    """Write AIVEN_SSL_CA PEM content from env to a temp file if provided."""
    global _CA_CERT_FILE
    if _CA_CERT_FILE and os.path.exists(_CA_CERT_FILE):
        return _CA_CERT_FILE

    ca_pem = os.getenv("AIVEN_SSL_CA", "").strip()
    if not ca_pem:
        return None

    # Support escaped newlines if pasted as a single-line env var on Render
    normalized = ca_pem.replace("\\n", "\n")
    fd, path = tempfile.mkstemp(prefix="aiven-ca-", suffix=".pem")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(normalized)
    _CA_CERT_FILE = path
    return _CA_CERT_FILE


def normalize_database_url(raw_url: str | None) -> str:
    """Normalize Aiven/Render PostgreSQL URLs for SQLAlchemy + psycopg3."""
    if not raw_url or not raw_url.strip():
        return f"sqlite:///{(BASE_DIR / 'portfolio.db').as_posix()}"

    url = raw_url.strip()
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://") :]
    elif url.startswith("postgresql+psycopg2://"):
        url = "postgresql+psycopg://" + url[len("postgresql+psycopg2://") :]

    if url.startswith("postgresql+psycopg://"):
        parsed = urlparse(url)
        query = dict(parse_qsl(parsed.query, keep_blank_values=True))
        if "sslmode" not in query:
            query["sslmode"] = "require"
        ca_path = _ensure_aiven_ca_file()
        if ca_path and "sslrootcert" not in query:
            query["sslrootcert"] = ca_path
        url = urlunparse(parsed._replace(query=urlencode(query)))

    return url


def build_engine(database_url: str | None = None):
    """Create SQLAlchemy engine with appropriate settings for Postgres or SQLite."""
    db_url = normalize_database_url(
        database_url if database_url is not None else os.getenv("DATABASE_URL")
    )
    if db_url.startswith("sqlite"):
        return create_engine(
            db_url,
            connect_args={"check_same_thread": False},
            future=True,
        )
    return create_engine(
        db_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        future=True,
    )


engine = build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


class Base(DeclarativeBase):
    pass


def get_db():
    """Yield a transactional database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
