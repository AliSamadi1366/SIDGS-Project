"""LoadEventsControl of Event Management. See SDS 5.1.4."""
import csv
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable

from app.errors import EventFormatError, NotFoundError
from app.event_management.event import Event

REQUIRED_COLUMNS = ("eventId", "category", "description", "location", "date", "time")
DATE_FORM = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_FORM = re.compile(r"^\d{2}:\d{2}$")


@dataclass(frozen=True)
class RejectedRecord:
    """One record that was not loaded, with its position and the reason."""

    position: int  # 1 = first record after the header line
    event_id: str
    reason: str
    duplicate: bool = False  # True: the ID is already loaded and the researcher may replace it


@dataclass
class LoadReport:
    """Result of one load. See SDS 5.1.4, getReport()."""

    accepted: int = 0
    rejected: list[RejectedRecord] = field(default_factory=list)
    replaced: list[str] = field(default_factory=list)  # IDs replaced after confirmation


def _never_confirm(event_id: str) -> bool:
    """Default answer when a duplicate ID is found: do not replace."""
    return False


class LoadEventsControl:
    """Reads an event file, checks each record and creates the Event objects."""

    def __init__(self, events: dict[str, Event] | None = None) -> None:
        """Create the control object.

        Args:
            events: The events that are already loaded (event ID -> Event).
                A new empty store is used if none is given.
        """
        self.events: dict[str, Event] = events if events is not None else {}
        self._report = LoadReport()

    def load_file(
        self,
        file: Path,
        confirm_replacement: Callable[[str], bool] = _never_confirm,
    ) -> LoadReport:
        """Load a CSV event file.

        A rejected record never stops the loading of the other records. A record
        whose ID is already loaded is reported as a duplicate and replaces the
        loaded Event only if ``confirm_replacement`` returns True for that ID.

        Args:
            file: The CSV file with the columns eventId, category, description,
                location, date and time.
            confirm_replacement: Asks the researcher whether a duplicate ID may
                replace the loaded event.

        Returns:
            The load report (also available later from get_report()).

        Raises:
            NotFoundError: The file does not exist.
            EventFormatError: The file cannot be read or has no required columns.
        """
        path = Path(file)
        if not path.is_file():
            raise NotFoundError(f"Event file '{path.name}' was not found.")
        report = LoadReport()
        seen_in_file: set[str] = set()
        try:
            with path.open(newline="", encoding="utf-8-sig") as handle:
                reader = csv.DictReader(handle)
                missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
                if missing:
                    raise EventFormatError(
                        f"Event file '{path.name}' has no column: {', '.join(missing)}."
                    )
                for position, row in enumerate(reader, start=1):
                    self._load_record(position, row, seen_in_file, confirm_replacement, report)
        except (UnicodeDecodeError, csv.Error) as error:
            raise EventFormatError(f"Event file '{path.name}' cannot be read.") from error
        self._report = report
        return report

    def get_report(self) -> LoadReport:
        """Return the load report of the latest load."""
        return self._report

    def _load_record(
        self,
        position: int,
        row: dict[str, str | None],
        seen_in_file: set[str],
        confirm_replacement: Callable[[str], bool],
        report: LoadReport,
    ) -> None:
        """Check one record and add it to the events or to the rejected list."""
        values = {name: (row.get(name) or "").strip() for name in REQUIRED_COLUMNS}
        event_id = values["eventId"]
        reason = self._validate(values, seen_in_file)
        if reason:
            report.rejected.append(RejectedRecord(position, event_id, reason))
            return
        seen_in_file.add(event_id)
        event = Event(
            event_id, values["category"], values["description"],
            values["location"], values["date"], values["time"],
        )
        if event_id in self.events:
            if not confirm_replacement(event_id):
                report.rejected.append(RejectedRecord(
                    position, event_id, f"event ID {event_id} already exists (duplicate)",
                    duplicate=True))
                return
            report.replaced.append(event_id)
        self.events[event_id] = event
        report.accepted += 1

    @staticmethod
    def _validate(values: dict[str, str], seen_in_file: set[str]) -> str:
        """Return the reason a record is invalid, or an empty string if it is valid."""
        if not values["eventId"]:
            return "event ID is empty"
        if values["eventId"] in seen_in_file:
            return f"event ID {values['eventId']} appears twice in the file (duplicate)"
        if not values["description"]:
            return "description is empty"
        if not values["location"]:
            return "location is empty"
        if not _is_valid(values["date"], DATE_FORM, "%Y-%m-%d"):
            return f"date '{values['date']}' is not in the form YYYY-MM-DD"
        if not _is_valid(values["time"], TIME_FORM, "%H:%M"):
            return f"time '{values['time']}' is not in the form HH:MM"
        return ""


def _is_valid(text: str, form: re.Pattern[str], pattern: str) -> bool:
    """Check the written form first, then that the date or time really exists."""
    if not form.match(text):
        return False
    try:
        datetime.strptime(text, pattern)
    except ValueError:
        return False
    return True
