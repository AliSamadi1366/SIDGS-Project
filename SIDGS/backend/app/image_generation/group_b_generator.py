"""GroupBGenerator of Image Generation. See SDS 5.2.5.

OWNER: Seher Gurel Mousselli
"""
from app.image_generation.image_generator import ImageGenerator


class GroupBGenerator(ImageGenerator):
    """Group B: a language model writes a detailed prompt from the event and its context."""

    group = "B"

    def build_prompt(self) -> str:
        """Return a prompt written by the language model from the event and its context.

        Raises:
            SidgsError: The event has no context yet (generate or type it first).
            AIServiceError: The language model failed. Never fall back to a Group A prompt.
        """
        # TODO (Seher):
        #   1. If self._event.context is None, raise SidgsError("Event ... has no context ...")
        #      (from app.errors import SidgsError)
        #   2. return self._ai_service.write_prompt(self._event, self._event.context)
        raise NotImplementedError("Group B is not written yet (Seher).")
