"""Placeholder models: used while USE_REAL_AI=false (Dr. Li: "use a placeholder image").

They cost nothing and need no internet, so the whole system can be built and
tested before the first real API call.
"""
import io
import textwrap

from PIL import Image, ImageDraw


class PlaceholderImageModel:
    """Draws a simple PNG with the prompt written on it."""

    def generate_image(self, prompt: str) -> bytes:
        image = Image.new("RGB", (512, 512), (70, 110, 160))
        draw = ImageDraw.Draw(image)
        draw.rectangle((16, 16, 495, 495), outline=(255, 255, 255), width=3)
        draw.text((32, 32), "PLACEHOLDER IMAGE", fill=(255, 255, 255))
        lines = textwrap.wrap(prompt, width=70)[:28]
        for number, line in enumerate(lines):
            draw.text((32, 64 + number * 15), line, fill=(235, 235, 235))
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()


class PlaceholderTextModel:
    """Returns simple fixed answers instead of calling a language model."""

    def write_prompt(self, event, context, feedback: str = "") -> str:
        parts = [f"A realistic photo of {event.description}, at {event.location}, "
                 f"on {event.date} at about {event.time}."]
        if context:
            details = [f"{name}: {value}" for name, value in vars(context).items() if value]
            parts.append("Details: " + "; ".join(details) + ".")
        if feedback:
            parts.append(f"Correction: {feedback}")
        return " ".join(parts)

    def write_context(self, event, fields: tuple[str, ...]) -> dict[str, str]:
        example = {"weather": "light rain", "season": "spring",
                   "landmarks": "traffic lights", "environment": "city street",
                   "lighting": "daylight"}
        return {name: example.get(name, "") for name in fields}

    def review_image(self, image: bytes, prompt: str) -> str:
        return "Placeholder review: make the weather and lighting match the context."
