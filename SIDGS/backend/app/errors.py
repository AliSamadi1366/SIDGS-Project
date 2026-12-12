"""Shared exception classes of SIDGS (Coding Convention, Error Handling)."""


class SidgsError(Exception):
    """Base class of all SIDGS errors."""


class EventFormatError(SidgsError):
    """The event file cannot be read as a list of events (the whole file is bad)."""


class NotFoundError(SidgsError):
    """A file or an object that was asked for does not exist."""


class AIServiceError(SidgsError):
    """An AI model call failed, also after the retries of AIServiceInterface."""


class ModelCallError(Exception):
    """Raised by a model client when one single call to the model fails."""
