"""TC4 - Validate Model Call Retry Functionality (SRS 3.4.1, SDS 5.2.6).

Driver: this test class. Stubs: FakeImageModel and FakeSleep (no real AI model
is called and nothing waits).
"""

import pytest

from app.ai_service_access.ai_service_interface import AIServiceInterface
from app.errors import AIServiceError, SidgsError
from tests.fakes.fake_image_model import (
    FAKE_IMAGE,
    PROVIDER_DETAIL,
    FakeImageModel,
    FakeSleep,
)

PROMPT_1 = (
    "A realistic photo of Two-car collision at an intersection, "
    "at Main Street and 2nd Avenue, on 2026-05-08 at about 08:15."
)
PROMPT_2 = (
    "A realistic photo of Freight train leaves the track, "
    "at Rail bridge over a river, on 2026-04-15 at about 09:00."
)
PROMPT_3 = (
    "A realistic photo of Truck hits a guardrail, "
    "at Highway exit ramp, on 2026-10-03 at about 18:30."
)
PROMPT_4 = (
    "A realistic photo of Passenger train derails on a curve, "
    "at Station Road crossing, on 2026-07-12 at about 16:20."
)


class TestAIServiceInterfaceCreateImage:
    """Tests for AIServiceInterface.create_image(), one test per iteration."""

    def _make_interface(
        self, failures: int
    ) -> tuple[AIServiceInterface, FakeImageModel, FakeSleep]:
        """Steps 1 and 2: the stubs and an interface that uses only them."""
        fake_model = FakeImageModel(failures)
        fake_sleep = FakeSleep()
        interface = AIServiceInterface(fake_model, sleep=fake_sleep)
        assert fake_model.attempts == 0
        return interface, fake_model, fake_sleep

    def _check_success(
        self, failures: int, prompt: str
    ) -> tuple[FakeImageModel, FakeSleep]:
        """Steps 3 to 6 for an iteration where the image is created."""
        interface, fake_model, fake_sleep = self._make_interface(failures)

        image = interface.create_image(prompt)

        assert image == FAKE_IMAGE
        assert fake_model.attempts == failures + 1
        assert fake_model.prompts == [prompt] * (failures + 1)
        assert len(fake_sleep.waits) == failures
        assert fake_sleep.waits == sorted(set(fake_sleep.waits))
        return fake_model, fake_sleep

    def test_create_image_no_failure_returns_image_after_one_attempt(self):
        """Iteration 1: the fake image model fails 0 times."""
        _, fake_sleep = self._check_success(0, PROMPT_1)
        assert fake_sleep.waits == []

    def test_create_image_one_failure_returns_image_after_two_attempts(self):
        """Iteration 2: the fake image model fails 1 time."""
        self._check_success(1, PROMPT_2)

    def test_create_image_two_failures_returns_image_after_three_attempts(self):
        """Iteration 3: the fake image model fails 2 times."""
        self._check_success(2, PROMPT_3)

    def test_create_image_three_failures_reports_error_after_three_attempts(self):
        """Iteration 4: the fake image model fails 3 times, so every try fails."""
        interface, fake_model, fake_sleep = self._make_interface(3)

        with pytest.raises(AIServiceError) as error_info:
            interface.create_image(PROMPT_4)

        assert fake_model.attempts == 3
        assert fake_model.prompts == [PROMPT_4] * 3
        assert len(fake_sleep.waits) == 2
        assert fake_sleep.waits[0] < fake_sleep.waits[1]
        error = error_info.value
        assert isinstance(error, SidgsError)
        assert "3 attempts" in str(error)
        assert PROVIDER_DETAIL not in str(error)
        assert error.__cause__ is not None
