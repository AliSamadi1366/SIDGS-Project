"""OpenAI models: used only when USE_REAL_AI=true in the .env file.

Dr. Li's key allows 200 images for the WHOLE team. Every real image is counted
in the database, and no image is created after IMAGE_LIMIT (set in .env).
"""
import base64
import json

from openai import OpenAI, OpenAIError

from app import database
from app.errors import AIServiceError, ModelCallError
from app.settings import Settings


class OpenAIImageModel:
    """Creates images with an OpenAI GPT Image model (Image API)."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = OpenAI(api_key=settings.openai_api_key)

    def generate_image(self, prompt: str) -> bytes:
        used, limit = database.images_used(), self._settings.image_limit
        if used >= limit:
            # AIServiceError is not retried: no image is created.
            raise AIServiceError(
                f"Image limit reached ({used} of {limit} on this computer). "
                "Ask the team before you change IMAGE_LIMIT in .env.")
        try:
            result = self._client.images.generate(
                model=self._settings.image_model,
                prompt=prompt,
                size=self._settings.image_size,
                quality=self._settings.image_quality,
            )
        except OpenAIError as error:
            raise ModelCallError(str(error)) from error
        database.add_image_use(self._settings.image_model)
        return base64.b64decode(result.data[0].b64_json)


class OpenAITextModel:
    """Writes prompts and contexts and reviews images with an OpenAI chat model."""

    def __init__(self, settings: Settings) -> None:
        self._model = settings.text_model
        self._client = OpenAI(api_key=settings.openai_api_key)

    def write_prompt(self, event, context, feedback: str = "") -> str:
        details = {name: value for name, value in vars(context).items() if value} if context else {}
        request = (
            "Write one detailed prompt (at most 120 words) for a realistic photo of this event. "
            "Use only the information given; do not invent people, text or logos.\n"
            f"Event: {event.description}\nLocation: {event.location}\n"
            f"Date: {event.date}\nTime: {event.time}\nContext: {json.dumps(details)}"
        )
        if feedback:
            request += f"\nA reviewer said the first image had these problems; fix them: {feedback}"
        return self._chat([{"type": "text", "text": request}])

    def write_context(self, event, fields: tuple[str, ...]) -> dict[str, str]:
        request = (
            f"Fill these context fields for the event: {', '.join(fields)}. "
            "Answer only with a JSON object with exactly these keys. "
            "Leave a field as an empty string if you cannot know it.\n"
            f"Category: {event.category}\nEvent: {event.description}\n"
            f"Location: {event.location}\nDate: {event.date}\nTime: {event.time}"
        )
        answer = self._chat([{"type": "text", "text": request}], json_answer=True)
        try:
            values = json.loads(answer)
        except json.JSONDecodeError as error:
            raise ModelCallError("The context answer was not valid JSON.") from error
        return {name: str(values.get(name, "")) for name in fields}

    def review_image(self, image: bytes, prompt: str) -> str:
        data_url = "data:image/png;base64," + base64.b64encode(image).decode()
        request = ("Review this image against its prompt. In at most 3 short sentences, "
                   f"say what does not match the prompt.\nPrompt: {prompt}")
        return self._chat([{"type": "text", "text": request},
                           {"type": "image_url", "image_url": {"url": data_url}}])

    def _chat(self, content: list[dict], json_answer: bool = False) -> str:
        options = {"response_format": {"type": "json_object"}} if json_answer else {}
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": content}],
                **options,
            )
        except OpenAIError as error:
            raise ModelCallError(str(error)) from error
        return (response.choices[0].message.content or "").strip()
