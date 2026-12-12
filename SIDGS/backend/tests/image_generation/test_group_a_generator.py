"""TC2 - Validate Group A Image Functionality (SRS FR-3, SDS 5.2.5).

Driver: this test class. Stub: FakeAIService (no real AI model is called).
"""
from app.event_management.context import Context
from app.event_management.event import Event
from app.image_generation.group_a_generator import GroupAGenerator
from tests.fakes.fake_ai_service import FakeAIService


class TestGroupAGenerator:
    """Tests for GroupAGenerator.build_prompt(), one test per iteration."""

    def setup_method(self):
        """Give every test a new stub."""
        self.fake_ai = FakeAIService()

    def _check_prompt(self, event):
        """Build the prompt and check the rules that hold for every event."""
        prompt = GroupAGenerator(event, self.fake_ai).build_prompt()
        assert event.description in prompt
        assert event.location in prompt
        assert event.date in prompt
        assert event.time in prompt
        assert event.category not in prompt
        assert self.fake_ai.calls == []
        return prompt

    def test_build_prompt_with_context_uses_only_basic_info(self):
        """Iteration 1: event with context."""
        event = Event("E-001", "Vehicle collision", "Two-car collision at an intersection",
                      "Main Street and 2nd Avenue", "2026-05-08", "08:15",
                      Context(weather="rain", season="spring"))
        prompt = self._check_prompt(event)
        assert "rain" not in prompt
        assert "spring" not in prompt

    def test_build_prompt_without_context_uses_only_basic_info(self):
        """Iteration 2: event without context."""
        event = Event("E-002", "Rail derailment", "Freight train leaves the track",
                      "Rail bridge over a river", "2026-04-15", "09:00")
        self._check_prompt(event)

    def test_build_prompt_with_other_context_uses_only_basic_info(self):
        """Iteration 3: event with other context."""
        event = Event("E-003", "Vehicle collision", "Truck hits a guardrail",
                      "Highway exit ramp", "2026-10-03", "18:30",
                      Context(lighting="night", landmarks="gas station"))
        prompt = self._check_prompt(event)
        assert "night" not in prompt
        assert "gas station" not in prompt
