"""Event of Event Management. See SDS 5.1.1."""
from dataclasses import dataclass

from app.event_management.context import Context


@dataclass(frozen=True)
class Event:
    """Basic information of one event."""

    event_id: str
    category: str
    description: str
    location: str
    date: str  # YYYY-MM-DD
    time: str  # HH:MM
    context: Context | None = None

    def get_basic_info(self) -> dict[str, str]:
        """Return the only fields that a Group A prompt may use."""
        return {
            "description": self.description,
            "location": self.location,
            "date": self.date,
            "time": self.time,
        }
