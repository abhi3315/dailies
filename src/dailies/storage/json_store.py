"""JSON file storage for habits."""

from __future__ import annotations

import json
import logging
import shutil
from datetime import date
from pathlib import Path
from typing import Protocol

from dailies.config import DATA_DIR, DATA_FILE, ensure_data_dir
from dailies.models import Habit, HabitStore

logger = logging.getLogger(__name__)


class StorageError(Exception):
    """Base exception for storage errors."""

    pass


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
        self.backup_path = self.path.with_suffix(".json.bak")

    def load(self) -> HabitStore:
        """Load habits from JSON file."""
        # Try main file first
        if self.path.exists():
            try:
                data = self.path.read_text()
                if data.strip():
                    return HabitStore.model_validate_json(data)
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(f"Failed to parse main file: {e}")
            except (OSError, PermissionError) as e:
                logger.warning(f"Failed to read main file: {e}")

        # Try backup if main file failed
        if self.backup_path.exists():
            try:
                data = self.backup_path.read_text()
                if data.strip():
                    logger.info("Recovered from backup file")
                    store = HabitStore.model_validate_json(data)
                    # Restore main file from backup
                    self.save(store)
                    return store
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(f"Failed to parse backup: {e}")
            except (OSError, PermissionError) as e:
                logger.warning(f"Failed to read backup: {e}")

        # Start fresh
        return HabitStore()

    def save(self, store: HabitStore) -> None:
        """Save habits to JSON file with atomic write."""
        ensure_data_dir()

        # Convert to dict and handle date serialization
        data = store.model_dump()
        for habit in data["habits"]:
            habit["completions"] = sorted([
                d.isoformat() if isinstance(d, date) else d
                for d in habit["completions"]
            ])
            if isinstance(habit["created_at"], date):
                habit["created_at"] = habit["created_at"].isoformat()

        json_data = json.dumps(data, indent=2)

        # Atomic write: write to temp file, then rename
        temp_path = self.path.with_suffix(".json.tmp")

        try:
            # Write to temp file
            temp_path.write_text(json_data)

            # Backup existing file
            if self.path.exists():
                shutil.copy2(self.path, self.backup_path)

            # Atomic rename
            temp_path.rename(self.path)

        except (OSError, PermissionError) as e:
            # Clean up temp file if it exists
            if temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass
            logger.error(f"Failed to save: {e}")
            raise StorageError(f"Failed to save habits: {e}") from e

    def export_data(self) -> str:
        """Export all data as JSON string."""
        if self.path.exists():
            return self.path.read_text()
        return "{}"

    def get_data_location(self) -> Path:
        """Get the data file location."""
        return self.path


# Default storage instance
_default_storage: JSONStorage | None = None


def get_storage() -> JSONStorage:
    """Get the default storage instance."""
    global _default_storage
    if _default_storage is None:
        _default_storage = JSONStorage()
    return _default_storage
