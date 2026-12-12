"""GenerateImageControl of Image Generation. See SDS 5.2.2.

Creates a GenerationRequest and the generator of the chosen group, and runs it in
the background so the researcher does not have to wait.
"""
import logging
import threading

from app import database
from app.errors import NotFoundError, SidgsError
from app.image_generation.generation_request import FAILED, FINISHED, RUNNING
from app.image_generation.group_a_generator import GroupAGenerator
from app.image_generation.group_b_generator import GroupBGenerator
from app.image_generation.group_c_generator import GroupCGenerator

GENERATORS = {"A": GroupAGenerator, "B": GroupBGenerator, "C": GroupCGenerator}

logger = logging.getLogger(__name__)


class GenerateImageControl:
    """Manages image requests."""

    def __init__(self, ai_service) -> None:
        self._ai_service = ai_service

    def start(self, event_id: str, group: str) -> int:
        """Create a request and run it in the background; return the request ID.

        Raises:
            NotFoundError: The event is not loaded.
            SidgsError: The group is not A, B or C.
        """
        if group not in GENERATORS:
            raise SidgsError(f"Group {group} does not exist; choose A, B or C.")
        event = database.get_event(event_id)
        if event is None:
            raise NotFoundError(f"Event {event_id} is not loaded.")
        request_id = database.create_request(event_id, group)
        generator = GENERATORS[group](event, self._ai_service)
        threading.Thread(target=self._run, args=(request_id, generator), daemon=True).start()
        return request_id

    def get_status(self, event_id: str | None = None) -> list[dict]:
        """Return the requests (of one event) with their status."""
        return database.list_requests(event_id)

    @staticmethod
    def _run(request_id: int, generator) -> None:
        """Run one request: waiting -> running -> finished or failed."""
        database.update_request(request_id, RUNNING)
        try:
            record_id = generator.generate()
        except NotImplementedError as error:
            database.update_request(request_id, FAILED, str(error))
        except SidgsError as error:
            database.update_request(request_id, FAILED, str(error))
        except Exception:  # an unexpected error must never leave the request "running"
            logger.exception("Request %s failed.", request_id)
            database.update_request(request_id, FAILED, "Unexpected error; see the server log.")
        else:
            database.update_request(request_id, FINISHED, record_id=record_id)
