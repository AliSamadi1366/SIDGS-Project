"""AIServiceInterface of AI Service Access. See SDS 5.2.6.

The only class that talks to the outside AI models (Facade pattern). Every call
is tried again up to MAX_RETRIES times, waiting a little longer each time.
"""

import logging
import time
from collections.abc import Callable
from typing import Any, Protocol

from app.errors import AIServiceError, ModelCallError

MAX_RETRIES = 2
RETRY_WAIT_SECONDS = 1.0

logger = logging.getLogger(__name__)


class ImageModel(Protocol):
    """What AIServiceInterface needs from an image model client."""

    def generate_image(self, prompt: str) -> bytes:
        """Create one image from the prompt or raise ModelCallError."""


class TextModel(Protocol):
    """What AIServiceInterface needs from a language (and multimodal) model client."""

    def write_prompt(self, event, context, feedback: str = "") -> str:
        """Write a detailed image prompt or raise ModelCallError."""

    def write_context(self, event, fields: tuple[str, ...]) -> dict[str, str]:
        """Fill the context template fields or raise ModelCallError."""

    def review_image(self, image: bytes, prompt: str) -> str:
        """Review an image against its prompt or raise ModelCallError."""


class AIServiceInterface:
    """The only class that talks to the outside AI models (Facade pattern)."""

    def __init__(
        self,
        image_model: ImageModel,
        text_model: TextModel | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        """Create the interface.

        Args:
            image_model: Client of the image model. A test gives a fake one.
            text_model: Client of the language model. A test gives a fake one.
            sleep: Function that waits between two tries. A test gives a fake.
        """
        self._image_model = image_model
        self._text_model = text_model
        self._sleep = sleep

    def create_image(self, prompt: str) -> bytes:
        """Ask the image model to create an image (PNG bytes)."""
        return self._with_retry("image", self._image_model.generate_image, prompt)

    def write_prompt(self, event, context, feedback: str = "") -> str:
        """Ask the language model to write a detailed prompt (Groups B and C)."""
        return self._with_retry("prompt", self._text_model.write_prompt,
                                event, context, feedback)

    def write_context(self, event, fields: tuple[str, ...]) -> dict[str, str]:
        """Ask the language model to fill the context template (SDS 5.1.5)."""
        return self._with_retry("context", self._text_model.write_context, event, fields)

    def review_image(self, image: bytes, prompt: str) -> str:
        """Ask the multimodal model to review an image (Group C)."""
        return self._with_retry("review", self._text_model.review_image, image, prompt)

    def _with_retry(self, name: str, call: Callable[..., Any], *args: Any) -> Any:
        """Run one model call; retry it if it fails.

        Raises:
            AIServiceError: Every try failed.
        """
        total_attempts = MAX_RETRIES + 1
        last_error: ModelCallError | None = None
        for attempt in range(1, total_attempts + 1):
            try:
                return call(*args)
            except ModelCallError as error:
                last_error = error
                logger.warning("%s model call failed (attempt %d of %d).",
                               name.capitalize(), attempt, total_attempts)
                if attempt <= MAX_RETRIES:
                    self._sleep(RETRY_WAIT_SECONDS * attempt)
        if name == "image":
            message = f"The image could not be created after {total_attempts} attempts."
        else:
            message = f"The {name} model call failed after {total_attempts} attempts."
        raise AIServiceError(message) from last_error
