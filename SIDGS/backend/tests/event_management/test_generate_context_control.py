"""GenerateContextControl.generate() (SRS FR-11, SDS 5.1.5).

Driver: this test file. Stub: FakeContextAI (no real AI model is called).
"""
import pytest

from app import database
from app.ai_service_access.ai_service_interface import AIServiceInterface
from app.ai_service_access.placeholder_models import PlaceholderImageModel, PlaceholderTextModel
from app.errors import AIServiceError, NotFoundError
from app.event_management.context import Context
from app.event_management.event import Event
from app.event_management.generate_context_control import (
    CONTEXT_TEMPLATE, GenerateContextControl, missing_fields)

FULL_ANSWER = {"weather": "light rain", "season": "spring", "landmarks": "traffic lights",
               "environment": "city street", "lighting": "daylight"}


class FakeContextAI:
    """Has the write_context() of AIServiceInterface; answers with a fixed value."""

    def __init__(self, answer=None, error=None):
        self.answer = FULL_ANSWER if answer is None else answer
        self.error = error
        self.calls = []

    def write_context(self, event, template):
        self.calls.append((event, template))
        if self.error:
            raise self.error
        return self.answer


@pytest.fixture
def loaded_event(temp_data):
    """One event E-001 saved in the (temporary) database."""
    event = Event("E-001", "vehicle collision", "Two cars collided at an intersection",
                  "Main Street and 5th Avenue, Springfield", "2026-04-12", "08:30")
    database.save_event(event)
    return event


def test_generate_saves_and_returns_the_context(loaded_event):
    context = GenerateContextControl(FakeContextAI()).generate("E-001")
    assert context == Context(**FULL_ANSWER)
    assert database.get_event("E-001").context == context


def test_generate_sends_the_event_and_the_template_to_the_model(loaded_event):
    ai = FakeContextAI()
    GenerateContextControl(ai).generate("E-001")
    assert len(ai.calls) == 1
    event, template = ai.calls[0]
    assert event.event_id == "E-001"
    assert event.category == "vehicle collision"
    assert template == CONTEXT_TEMPLATE


def test_generate_drops_fields_that_are_not_in_the_template(loaded_event):
    answer = {**FULL_ANSWER, "mood": "tense", "driver": "unknown"}
    context = GenerateContextControl(FakeContextAI(answer)).generate("E-001")
    assert set(vars(context)) == set(CONTEXT_TEMPLATE)
    assert context == Context(**FULL_ANSWER)


def test_generate_leaves_a_field_empty_that_the_model_cannot_fill(loaded_event):
    answer = {**FULL_ANSWER, "landmarks": ""}
    del answer["lighting"]
    context = GenerateContextControl(FakeContextAI(answer)).generate("E-001")
    assert context.landmarks == ""
    assert context.lighting == ""
    assert context.weather == "light rain"
    assert missing_fields(context) == ["landmarks", "lighting"]
    assert database.get_event("E-001").context.weather == "light rain"


def test_generate_cleans_the_values(loaded_event):
    answer = {**FULL_ANSWER, "weather": "  heavy rain  ", "season": None, "lighting": 7}
    context = GenerateContextControl(FakeContextAI(answer)).generate("E-001")
    assert context.weather == "heavy rain"
    assert context.season == ""
    assert context.lighting == "7"


def test_generate_creates_no_context_if_the_model_call_fails(loaded_event):
    ai = FakeContextAI(error=AIServiceError("The context model call failed after 3 attempts."))
    with pytest.raises(AIServiceError):
        GenerateContextControl(ai).generate("E-001")
    assert database.get_event("E-001").context is None


def test_generate_creates_no_context_if_the_answer_has_the_wrong_form(loaded_event):
    with pytest.raises(AIServiceError):
        GenerateContextControl(FakeContextAI("just some text")).generate("E-001")
    assert database.get_event("E-001").context is None


def test_generate_for_an_event_that_is_not_loaded_raises_not_found(temp_data):
    ai = FakeContextAI()
    with pytest.raises(NotFoundError):
        GenerateContextControl(ai).generate("E-404")
    assert ai.calls == []


def test_generate_again_replaces_the_earlier_context(loaded_event):
    database.save_context("E-001", Context(weather="snow"))
    context = GenerateContextControl(FakeContextAI()).generate("E-001")
    assert database.get_event("E-001").context == context
    assert context.weather == "light rain"


def test_generate_works_with_the_real_interface_and_the_placeholder_model(loaded_event):
    ai = AIServiceInterface(PlaceholderImageModel(), PlaceholderTextModel())
    context = GenerateContextControl(ai).generate("E-001")
    assert missing_fields(context) == []
    assert database.get_event("E-001").context == context


def test_missing_fields_of_an_empty_context_names_every_field():
    assert missing_fields(Context()) == list(CONTEXT_TEMPLATE)
