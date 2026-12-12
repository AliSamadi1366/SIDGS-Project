"""Context of an event. See SDS 5.1.2."""
from dataclasses import dataclass


@dataclass
class Context:
    """Extra information about one event."""

    weather: str = ""
    season: str = ""
    landmarks: str = ""
    environment: str = ""
    lighting: str = ""
