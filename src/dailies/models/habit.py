"""Habit data model."""

from __future__ import annotations

from datetime import date
from uuid import uuid4

from pydantic import BaseModel, Field


class Habit(BaseModel):
    """A habit to track daily."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str
    created_at: date = Field(default_factory=date.today)
    completions: set[date] = Field(default_factory=set)
    archived: bool = False

    def is_completed_on(self, day: date) -> bool:
        """Check if habit was completed on a specific date."""
        return day in self.completions

    def is_completed_today(self) -> bool:
        """Check if habit is completed today."""
        return self.is_completed_on(date.today())

    def toggle_completion(self, day: date | None = None) -> bool:
        """Toggle completion for a date. Returns new completion state."""
        day = day or date.today()
        if day in self.completions:
            self.completions.discard(day)
            return False
        else:
            self.completions.add(day)
            return True

    def complete(self, day: date | None = None) -> None:
        """Mark habit as complete for a date."""
        self.completions.add(day or date.today())

    def uncomplete(self, day: date | None = None) -> None:
        """Remove completion for a date."""
        self.completions.discard(day or date.today())


class HabitStore(BaseModel):
    """Container for all habits with versioning for future migrations."""

    version: int = 1
    habits: list[Habit] = Field(default_factory=list)
