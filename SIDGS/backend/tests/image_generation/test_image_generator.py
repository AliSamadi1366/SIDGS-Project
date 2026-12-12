"""ImageGenerator.generate() (Template Method): the image and its record are saved together.

Example of a test that uses the database (fixture temp_data) - copy this style.
"""
from app import database
from app.ai_service_access.ai_service_interface import AIServiceInterface
from app.ai_service_access.placeholder_models import PlaceholderImageModel, PlaceholderTextModel
from app.event_management.event import Event
from app.image_generation.group_a_generator import GroupAGenerator


def test_generate_group_a_saves_image_file_and_record(temp_data):
    event = Event("E-001", "vehicle collision", "Two cars collided", "Main Street",
                  "2026-04-12", "08:30")
    database.save_event(event)
    ai = AIServiceInterface(PlaceholderImageModel(), PlaceholderTextModel())

    record_id = GroupAGenerator(event, ai).generate()

    record = database.get_record(record_id)
    assert record["event_id"] == "E-001"
    assert record["grp"] == "A"
    assert record["context_used"] == ""
    assert (temp_data / "images" / record["image_file"]).is_file()
