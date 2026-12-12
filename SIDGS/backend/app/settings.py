"""Settings of AI Service Access. See SDS 5.2.7.

The administrator's choices are read once from the .env file when the system
starts. Keys never appear in the code or on a screen.
"""
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    """The AI models to use, their access key and where files are saved."""

    use_real_ai: bool
    openai_api_key: str
    image_model: str
    image_size: str
    image_quality: str
    text_model: str
    image_limit: int
    data_dir: Path

    @property
    def images_dir(self) -> Path:
        """Folder where the image files are saved."""
        return self.data_dir / "images"

    @property
    def db_path(self) -> Path:
        """SQLite file where events and image records are saved."""
        return self.data_dir / "sidgs.db"


@lru_cache
def get_settings() -> Settings:
    """Read the .env file once and return the settings.

    Raises:
        RuntimeError: A required setting is missing (the message names it).
    """
    load_dotenv(BACKEND_DIR / ".env")
    use_real_ai = os.getenv("USE_REAL_AI", "false").strip().lower() == "true"
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if use_real_ai and not key:
        raise RuntimeError("Setting OPENAI_API_KEY is missing in the .env file.")
    data_dir = Path(os.getenv("DATA_DIR", "data"))
    if not data_dir.is_absolute():
        data_dir = BACKEND_DIR / data_dir
    settings = Settings(
        use_real_ai=use_real_ai,
        openai_api_key=key,
        image_model=os.getenv("IMAGE_MODEL", "gpt-image-1"),
        image_size=os.getenv("IMAGE_SIZE", "1024x1024"),
        image_quality=os.getenv("IMAGE_QUALITY", "medium"),
        text_model=os.getenv("TEXT_MODEL", "gpt-4o-mini"),
        image_limit=int(os.getenv("IMAGE_LIMIT", "5")),
        data_dir=data_dir,
    )
    settings.images_dir.mkdir(parents=True, exist_ok=True)
    return settings
