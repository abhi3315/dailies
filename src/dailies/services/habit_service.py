"""Business logic for habit management."""

from __future__ import annotations

from datetime import date, timedelta

from dailies.models import Habit, HabitStore
from dailies.storage import JSONStorage, get_storage


class HabitService:
    """Service for managing habits and calculating statistics."""

    def __init__(self, storage: JSONStorage | None = None) -> None:
        """Initialize service with optional custom storage."""
        self.storage = storage or get_storage()
        self._store: HabitStore | None = None

    @property
    def store(self) -> HabitStore:
        """Lazy load the habit store."""
        if self._store is None:
            self._store = self.storage.load()
        return self._store

    def _save(self) -> None:
        """Save current state to storage."""
        if self._store is not None:
            self.storage.save(self._store)

    def get_active_habits(self) -> list[Habit]:
        """Get all non-archived habits."""
        return [h for h in self.store.habits if not h.archived]

    def get_habit_by_id(self, habit_id: str) -> Habit | None:
        """Find a habit by its ID."""
        for habit in self.store.habits:
            if habit.id == habit_id:
                return habit
        return None

    def add_habit(self, name: str) -> Habit:
        """Create and add a new habit."""
        habit = Habit(name=name)
        self.store.habits.append(habit)
        self._save()
        return habit

    def delete_habit(self, habit_id: str, hard_delete: bool = False) -> bool:
        """Delete or archive a habit. Returns True if found."""
        habit = self.get_habit_by_id(habit_id)
        if habit is None:
            return False

        if hard_delete:
            self.store.habits.remove(habit)
        else:
            habit.archived = True

        self._save()
        return True

    def toggle_habit(self, habit_id: str, day: date | None = None) -> bool | None:
        """Toggle habit completion. Returns new state or None if not found."""
        habit = self.get_habit_by_id(habit_id)
        if habit is None:
            return None

        result = habit.toggle_completion(day)
        self._save()
        return result

    def calculate_streak(self, habit: Habit) -> int:
        """Calculate current streak for a habit.

        Streak counts consecutive days ending at today (if completed)
        or yesterday (if today not yet completed).
        """
        if not habit.completions:
            return 0

        today = date.today()

        # Start from today if completed, otherwise from yesterday
        if today in habit.completions:
            current = today
        elif (today - timedelta(days=1)) in habit.completions:
            current = today - timedelta(days=1)
        else:
            return 0

        streak = 0
        while current in habit.completions:
            streak += 1
            current -= timedelta(days=1)

        return streak

    def calculate_longest_streak(self, habit: Habit) -> int:
        """Calculate the longest streak ever for a habit."""
        if not habit.completions:
            return 0

        sorted_dates = sorted(habit.completions)
        longest = 1
        current = 1

        for i in range(1, len(sorted_dates)):
            if sorted_dates[i] - sorted_dates[i - 1] == timedelta(days=1):
                current += 1
                longest = max(longest, current)
            else:
                current = 1

        return longest

    def get_completion_rate(self, habit: Habit, days: int = 30) -> float:
        """Calculate completion rate for last N days (0.0 to 1.0)."""
        today = date.today()
        start_date = today - timedelta(days=days - 1)

        # Don't count days before habit was created
        if habit.created_at > start_date:
            start_date = habit.created_at

        total_days = (today - start_date).days + 1
        if total_days <= 0:
            return 0.0

        completed_days = sum(
            1 for d in habit.completions
            if start_date <= d <= today
        )

        return completed_days / total_days

    def get_completions_in_range(
        self, habit: Habit, start: date, end: date
    ) -> set[date]:
        """Get completions within a date range."""
        return {d for d in habit.completions if start <= d <= end}


# Default service instance
_default_service: HabitService | None = None


def get_habit_service() -> HabitService:
    """Get the default habit service instance."""
    global _default_service
    if _default_service is None:
        _default_service = HabitService()
    return _default_service
