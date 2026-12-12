"""filter_events(): filter by category and search on the Events page (SRS FR-2)."""
from app.event_management.event import Event
from app.event_management.event_filter import filter_events

EVENTS = [
    Event("E-003", "vehicle collision", "A truck hit a bus", "Highway 40 near Exit 12",
          "2026-03-04", "17:45"),
    Event("E-001", "vehicle collision", "Two cars collided", "Main Street, Springfield",
          "2026-04-12", "08:30"),
    Event("E-002", "rail derailment", "A freight train left the tracks",
          "Central Station, Springfield", "2026-06-20", "09:00"),
]


def ids(events):
    return [event.event_id for event in events]


def test_no_filter_returns_all_events_ordered_by_id():
    assert ids(filter_events(EVENTS)) == ["E-001", "E-002", "E-003"]


def test_category_keeps_only_that_category():
    assert ids(filter_events(EVENTS, category="vehicle collision")) == ["E-001", "E-003"]


def test_category_is_not_case_sensitive():
    assert ids(filter_events(EVENTS, category="Rail Derailment")) == ["E-002"]


def test_search_looks_in_description_and_location():
    assert ids(filter_events(EVENTS, search="truck")) == ["E-003"]
    assert ids(filter_events(EVENTS, search="springfield")) == ["E-001", "E-002"]


def test_search_looks_in_the_event_id():
    assert ids(filter_events(EVENTS, search="e-002")) == ["E-002"]


def test_category_and_search_work_together():
    assert ids(filter_events(EVENTS, "vehicle collision", "springfield")) == ["E-001"]


def test_no_match_returns_an_empty_list():
    assert filter_events(EVENTS, search="airplane") == []


def test_spaces_around_the_filter_text_are_ignored():
    assert ids(filter_events(EVENTS, category=" rail derailment ", search=" station ")) == ["E-002"]


def test_the_given_list_is_not_changed():
    events = list(EVENTS)
    filter_events(events, category="rail derailment")
    assert events == EVENTS
