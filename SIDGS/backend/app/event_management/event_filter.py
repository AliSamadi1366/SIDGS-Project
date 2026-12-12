"""Filter and search of the event list on the Events page (SRS FR-2, SDS 6.1, Table 6.1).

OWNER: Ali Samadi
"""
from app.event_management.event import Event


def filter_events(events: list[Event], category: str = "", search: str = "") -> list[Event]:
    """Return the events that match the category and the search text, ordered by ID.

    Args:
        events: The loaded events.
        category: Keep only events of this category (not case sensitive).
            An empty text keeps every category.
        search: Keep only events whose ID, description or location contains
            this text (not case sensitive). An empty text keeps every event.

    Returns:
        A new list; the given list is not changed.
    """
    category = category.strip().lower()
    search = search.strip().lower()
    matching = []
    for event in events:
        if category and event.category.lower() != category:
            continue
        if search and not any(
                search in text.lower()
                for text in (event.event_id, event.description, event.location)):
            continue
        matching.append(event)
    return sorted(matching, key=lambda event: event.event_id)
