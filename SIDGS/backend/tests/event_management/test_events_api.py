"""The Events API: upload with duplicate confirmation, filter and context (FR-1, FR-2, FR-11).

Uses the placeholder AI models and a temporary database: no real AI model is called.
"""
import importlib

import pytest
from fastapi.testclient import TestClient

from app import database
from app.ai_service_access import get_ai_service
from app.event_management.context import Context
from app.settings import get_settings

HEADER = "eventId,category,description,location,date,time\n"
FIRST = "E-001,vehicle collision,Two cars collided,Main Street,2026-04-12,08:30\n"
SECOND = "E-002,rail derailment,A freight train left the tracks,Central Station,2026-06-20,09:00\n"
NEW_FIRST = "E-001,rail derailment,A different event,Oak Street,2026-07-01,10:00\n"


@pytest.fixture
def client(temp_data):
    """A test client for the web app that works on the temporary database."""
    get_settings.cache_clear()
    get_ai_service.cache_clear()
    import app.main
    importlib.reload(app.main)
    return TestClient(app.main.app)


def upload(client, text, **params):
    files = {"file": ("events.csv", text.encode(), "text/csv")}
    response = client.post("/api/events/upload", files=files, params=params)
    assert response.status_code == 200, response.text
    return response.json()


def test_upload_loads_the_events(client):
    report = upload(client, HEADER + FIRST + SECOND)
    assert report["accepted"] == 2
    assert report["rejected"] == []
    assert [e["event_id"] for e in client.get("/api/events").json()] == ["E-001", "E-002"]


def test_upload_reports_a_duplicate_and_does_not_replace_it(client):
    upload(client, HEADER + FIRST)
    report = upload(client, HEADER + NEW_FIRST + SECOND)
    assert report["accepted"] == 1
    assert report["replaced"] == []
    assert [r["event_id"] for r in report["rejected"]] == ["E-001"]
    assert report["duplicates"] == [{"event_id": "E-001", "description": "Two cars collided"}]
    assert client.get("/api/events/E-001").json()["description"] == "Two cars collided"


def test_preview_saves_nothing_but_lists_the_duplicates(client):
    upload(client, HEADER + FIRST)
    report = upload(client, HEADER + NEW_FIRST + SECOND, preview="true")
    assert report["accepted"] == 1
    assert [d["event_id"] for d in report["duplicates"]] == ["E-001"]
    assert [e["event_id"] for e in client.get("/api/events").json()] == ["E-001"]


def test_upload_replaces_a_confirmed_duplicate(client):
    upload(client, HEADER + FIRST)
    report = upload(client, HEADER + NEW_FIRST + SECOND, replace_ids="E-001")
    assert report["replaced"] == ["E-001"]
    assert report["accepted"] == 2
    assert report["rejected"] == []
    assert client.get("/api/events/E-001").json()["description"] == "A different event"


def test_upload_replaces_only_the_confirmed_ids(client):
    upload(client, HEADER + FIRST + SECOND)
    changed_second = SECOND.replace("A freight train", "A changed train")
    report = upload(client, HEADER + NEW_FIRST + changed_second, replace_ids="E-002")
    assert report["replaced"] == ["E-002"]
    assert [r["event_id"] for r in report["rejected"]] == ["E-001"]
    assert client.get("/api/events/E-001").json()["description"] == "Two cars collided"
    assert "changed train" in client.get("/api/events/E-002").json()["description"]


def test_a_duplicate_inside_the_file_cannot_be_confirmed(client):
    report = upload(client, HEADER + FIRST + NEW_FIRST, replace="true")
    assert report["accepted"] == 1
    assert report["duplicates"] == []
    assert report["rejected"][0]["position"] == 2


def test_a_rejected_record_does_not_stop_the_others(client):
    bad = "E-009,vehicle collision,,Main Street,2026-04-12,08:30\n"
    report = upload(client, HEADER + bad + SECOND)
    assert report["accepted"] == 1
    assert "description" in report["rejected"][0]["reason"]


def test_upload_keeps_the_context_of_events_that_are_not_replaced(client):
    upload(client, HEADER + FIRST)
    database.save_context("E-001", Context(weather="rain"))
    upload(client, HEADER + FIRST + SECOND)
    assert client.get("/api/events/E-001").json()["context"]["weather"] == "rain"


def test_events_can_be_filtered_by_category_and_search(client):
    upload(client, HEADER + FIRST + SECOND)
    by_category = client.get("/api/events", params={"category": "rail derailment"}).json()
    assert [e["event_id"] for e in by_category] == ["E-002"]
    by_search = client.get("/api/events", params={"search": "main"}).json()
    assert [e["event_id"] for e in by_search] == ["E-001"]
    assert client.get("/api/events", params={"search": "airplane"}).json() == []


def test_generate_context_returns_the_fields_and_the_missing_list(client):
    upload(client, HEADER + FIRST)
    response = client.post("/api/events/E-001/context/generate")
    assert response.status_code == 200
    data = response.json()
    assert data["weather"] == "light rain"
    assert data["missing"] == []
    assert client.get("/api/events/E-001").json()["context"]["season"] == "spring"


def test_generate_context_for_an_unknown_event_is_a_clear_404(client):
    response = client.post("/api/events/E-404/context/generate")
    assert response.status_code == 404
    assert "E-404" in response.json()["error"]
