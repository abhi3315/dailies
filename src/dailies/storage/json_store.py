"""JSON file storage for habits."""

from datetime import date
from pathlib import Path
from typing import Protocol

from dailies.config import DATA_FILE, ensure_data_dir
from dailies.models import Habit, HabitStore


class HabitStorageProtocol(Protocol):
    """Protocol for habit storage backends.

    Implement this protocol to add new storage backends (SQLite, cloud, etc.)
    """

    def load(self) -> HabitStore:
        """Load all habits from storage."""
        ...

    def save(self, store: HabitStore) -> None:
        """Save all habits to storage."""
        ...


class JSONStorage:
    """JSON file-based storage implementation."""

    def __init__(self, path: Path | None = None) -> None:
        """Initialize storage with optional custom path."""
        self.path = path or DATA_FILE

    def load(self) -> HabitStore:
        """Load habits from JSON file."""
        if not self.path.exists():
            return HabitStore()

        try:
            data = self.path.read_text()
            return HabitStore.model_validate_json(data)
        except Exception:
            # If file is corrupted, start fresh
            # TODO: Add backup/recovery in future
            return HabitStore()

    def save(self, store: HabitStore) -> None:
        """Save habits to JSON file."""
        ensure_data_dir()

        # Custom serializer for date sets
        def serialize_dates(obj):
            if isinstance(obj, set):
                return sorted([d.isoformat() for d in obj])
            if isinstance(obj, date):
                return obj.isoformat()
            return obj

        # Convert to dict and handle date serialization
        data = store.model_dump()
        for habit in data["habits"]:
            habit["completions"] = sorted([
                d.isoformat() if isinstance(d, date) else d
                for d in habit["completions"]
            ])
            if isinstance(habit["created_at"], date):
                habit["created_at"] = habit["created_at"].isoformat()

        import json
        self.path.write_text(json.dumps(data, indent=2))


# Default storage instance
_default_storage: JSONStorage | None = None


def get_storage() -> JSONStorage:
    """Get the default storage instance."""
    global _default_storage
    if _default_storage is None:
        _default_storage = JSONStorage()
    return _default_storage
