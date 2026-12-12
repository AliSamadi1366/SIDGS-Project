"""FakeImageModel and FakeSleep: stubs used instead of the real image model."""

from app.errors import ModelCallError

FAKE_IMAGE = "test_image.png"
PROVIDER_DETAIL = "HTTP 503 from provider, request id 7f3a, key sk-FAKE-0000"


class FakeImageModel:
    """Fails the given number of times and then returns a fixed test image."""

    def __init__(self, failures: int) -> None:
        """Create the stub.

        Args:
            failures: How many calls fail before the first call that works.
        """
        self._failures = failures
        self.prompts: list[str] = []

    @property
    def attempts(self) -> int:
        """Return how many times the model was called."""
        return len(self.prompts)

    def generate_image(self, prompt: str) -> str:
        """Record the call, then fail or return the test image."""
        self.prompts.append(prompt)
        if self.attempts <= self._failures:
            raise ModelCallError(PROVIDER_DETAIL)
        return FAKE_IMAGE


class FakeSleep:
    """Replaces time.sleep: records the waiting times and does not wait."""

    def __init__(self) -> None:
        """Create the stub with no recorded waits."""
        self.waits: list[float] = []

    def __call__(self, seconds: float) -> None:
        """Record one waiting time."""
        self.waits.append(seconds)
