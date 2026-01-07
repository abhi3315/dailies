"""Application configuration and settings."""

from pathlib import Path

# Data directory location
DATA_DIR = Path.home() / ".dailies"
DATA_FILE = DATA_DIR / "data.json"


def ensure_data_dir() -> None:
    """Ensure the data directory exists."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
