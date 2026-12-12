"""GenerateContextControl of Event Management. See SDS 5.1.5.

OWNER: Ali Samadi
"""
from app import database
from app.errors import AIServiceError, NotFoundError
from app.event_management.context import Context

# The fields of the instructor's context template (SDS 5.1.2).
CONTEXT_TEMPLATE = database.CONTEXT_FIELDS


def missing_fields(context: Context) -> list[str]:
    """Return the template fields of a context that are empty."""
    return [name for name in CONTEXT_TEMPLATE if not getattr(context, name)]


class GenerateContextControl:
    """Creates the context of an event with a language model."""

    def __init__(self, ai_service) -> None:
        self._ai_service = ai_service

    def generate(self, event_id: str) -> Context:
        """Create, save and return the Context of one event.

        The model fills the fields of the template. A field it cannot fill stays
        empty (it is never invented) and can be found with missing_fields(). A
        context that was saved before for this event is replaced.

        Raises:
            NotFoundError: The event is not loaded.
            AIServiceError: The model call failed (no Context is created).
        """
        event = database.get_event(event_id)
        if event is None:
            raise NotFoundError(f"Event {event_id} is not loaded.")
        answer = self._ai_service.write_context(event, CONTEXT_TEMPLATE)
        if not isinstance(answer, dict):
            raise AIServiceError("The context answer of the model had the wrong form.")
        # Keep only the template fields; unknown fields are dropped.
        fields = {name: _clean(answer.get(name)) for name in CONTEXT_TEMPLATE}
        context = Context(**fields)
        database.save_context(event_id, context)
        return context


def _clean(value: object) -> str:
    """Return a field value as plain text without surrounding spaces."""
    return "" if value is None else str(value).strip()
