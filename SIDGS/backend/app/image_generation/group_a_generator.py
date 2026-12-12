"""GroupAGenerator of Image Generation. See SDS 5.2.5."""
from app.image_generation.image_generator import ImageGenerator


class GroupAGenerator(ImageGenerator):
    """Group A: the prompt uses only the basic event information."""

    group = "A"

    def build_prompt(self) -> str:
        """Return a prompt made only from description, location, date and time."""
        info = self._event.get_basic_info()
        return (f"A realistic photo of {info['description']}, at {info['location']}, "
                f"on {info['date']} at about {info['time']}.")
