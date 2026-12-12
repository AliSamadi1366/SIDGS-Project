"""FakeAIService: a stub used instead of the real AI models in tests."""


class FakeAIService:
    """Has the same methods as AIServiceInterface and records every call."""

    def __init__(self):
        self.calls = []

    def create_image(self, prompt):
        """Record the call and return a fixed test image."""
        self.calls.append("create_image")
        return "test_image.png"

    def write_prompt(self, event, context):
        """Record the call and return a fixed prompt."""
        self.calls.append("write_prompt")
        return "fake prompt"

    def write_context(self, event, template):
        """Record the call and return a fixed context."""
        self.calls.append("write_context")
        return "fake context"
