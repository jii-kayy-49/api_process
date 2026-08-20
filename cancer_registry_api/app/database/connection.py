import os


def get_database_url() -> str:
    """Return the configured database URL, or the local development default."""
    return os.getenv("DATABASE_URL", "sqlite:///./cancer_registry.db")