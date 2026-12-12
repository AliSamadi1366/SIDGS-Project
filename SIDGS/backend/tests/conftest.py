"""Shared test setup: a test that uses the database gets an empty one in a temp folder."""
import pytest

from app import database
from app.settings import get_settings


@pytest.fixture
def temp_data(tmp_path, monkeypatch):
    """Use an empty database and image folder in tmp_path (nothing real is changed)."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("USE_REAL_AI", "false")
    get_settings.cache_clear()
    database.init_db()
    yield tmp_path
    get_settings.cache_clear()
