"""ImageGenerator of Image Generation. See SDS 5.2.4.

Template Method pattern: generate() is the template method with the steps that
every group shares; build_prompt() is the step that each group gives.
"""
from abc import ABC, abstractmethod
from datetime import datetime

from app import database
from app.settings import get_settings


class ImageGenerator(ABC):
    """Abstract class: each group gives its own build_prompt()."""

    group = "?"

    def __init__(self, event, ai_service):
        self._event = event
        self._ai_service = ai_service

    @abstractmethod
    def build_prompt(self) -> str:
        """Return the prompt of this group."""

    def generate(self) -> int:
        """The common steps: build the prompt, create the image, save the record.

        Returns:
            The record ID of the final image.
        """
        prompt = self.build_prompt()
        image = self._ai_service.create_image(prompt)
        record_id = self._save(prompt, image)
        return self.after_first_image(prompt, image, record_id)

    def after_first_image(self, prompt: str, image: bytes, record_id: int) -> int:
        """Hook: nothing more for Groups A and B. Group C overrides it."""
        return record_id

    def _save(self, prompt: str, image: bytes, feedback: str = "",
              source_record: int | None = None, revision_number: int = 0) -> int:
        """Save the image file and its record together; return the record ID."""
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        file_name = f"{self._event.event_id}_{self.group}_{stamp}.png"
        (get_settings().images_dir / file_name).write_bytes(image)
        context = self._event.context
        context_used = "" if self.group == "A" or context is None else str(vars(context))
        return database.save_record(self._event.event_id, self.group, prompt, file_name,
                                    context_used, feedback, source_record, revision_number)
