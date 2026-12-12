"""AI Service Access: the only part of SIDGS that talks to the AI models."""
from functools import lru_cache

from app.ai_service_access.ai_service_interface import AIServiceInterface
from app.settings import get_settings


@lru_cache
def get_ai_service() -> AIServiceInterface:
    """Return the AI service: placeholder models, or OpenAI if USE_REAL_AI=true."""
    settings = get_settings()
    if settings.use_real_ai:
        from app.ai_service_access.openai_models import OpenAIImageModel, OpenAITextModel
        return AIServiceInterface(OpenAIImageModel(settings), OpenAITextModel(settings))
    from app.ai_service_access.placeholder_models import (
        PlaceholderImageModel, PlaceholderTextModel)
    return AIServiceInterface(PlaceholderImageModel(), PlaceholderTextModel())
