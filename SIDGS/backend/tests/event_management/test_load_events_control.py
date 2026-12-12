"""TC1 - Validate Load Event Data Functionality (SRS FR-1, SDS 5.1.4).

Driver: this test class. No AI model is used or called. The event files are
written to a temporary folder (pytest tmp_path), so nothing outside it changes.
Iterations 1 to 4 are the four iterations of the TC1 sheet; the other tests
cover the remaining cases of the Coding Convention (Table 8.1).
"""
import pytest

from app.errors import EventFormatError, NotFoundError
from app.event_management.load_events_control import LoadEventsControl

HEADER = "eventId,category,description,location,date,time"

# The data table of the TC1 sheet (one record per iteration).
VALID = 'E-001,vehicle collision,Two cars collided at an intersection,"Main Street and 5th Avenue, Springfield",2026-04-12,08:30'
MISSING_DESCRIPTION = 'E-002,rail derailment,,"Riverside Rail Yard, Springfield",2026-05-03,14:15'
WRONG_DATE = "E-003,vehicle collision,A truck hit the back of a bus on the highway,Highway 40 near Exit 12,12/04/2026,17:45"
DUPLICATE_ID = 'E-001,rail derailment,A freight train left the tracks near the station,"Central Station, Springfield",2026-06-20,09:00'

# Extra records for the other cases of the Coding Convention.
WRONG_TIME = "E-004,rail derailment,Freight cars left the rails at a crossing,Oak Street Crossing,2026-07-01,25:61"
IMPOSSIBLE_DATE = "E-005,vehicle collision,A van hit a pole,Elm Street,2026-13-40,10:00"
NOT_PADDED = "E-007,vehicle collision,A car hit a fence,Pine Road,2026-4-5,8:30"
OTHER_VALID = "E-006,rail derailment,A train stopped after a rail break,North Rail Yard,2026-08-09,11:20"


@pytest.fixture
def make_file(tmp_path):
    """Return a function that writes an event file and gives its path."""
    def write(name, *records, header=HEADER):
        path = tmp_path / name
        path.write_text("\n".join([header, *records]) + "\n", encoding="utf-8")
        return path
    return write


@pytest.fixture
def control_with_e001(make_file):
    """A control object in which E-001 (iteration 1) is already loaded."""
    control = LoadEventsControl()
    control.load_file(make_file("events_valid.csv", VALID))
    return control


class TestLoadEventsControl:
    """Tests for LoadEventsControl.load_file(file); one test per iteration."""

    def test_load_file_valid_record_is_accepted(self, make_file):
        """Iteration 1: a valid record is accepted and an Event is created."""
        control = LoadEventsControl()
        report = control.load_file(make_file("events_valid.csv", VALID))
        assert report.accepted == 1
        assert report.rejected == []
        assert list(control.events) == ["E-001"]
        event = control.events["E-001"]
        assert event.description == "Two cars collided at an intersection"
        assert event.date == "2026-04-12"
        assert event.time == "08:30"

    def test_load_file_missing_description_is_rejected(self, make_file, control_with_e001):
        """Iteration 2: an empty description rejects the record, with position and reason."""
        report = control_with_e001.load_file(
            make_file("events_missing_description.csv", MISSING_DESCRIPTION))
        assert report.accepted == 0
        assert len(report.rejected) == 1
        rejected = report.rejected[0]
        assert rejected.position == 1
        assert rejected.event_id == "E-002"
        assert "description is empty" in rejected.reason
        assert list(control_with_e001.events) == ["E-001"]

    def test_load_file_wrong_date_format_is_rejected(self, make_file, control_with_e001):
        """Iteration 3: a date not in YYYY-MM-DD rejects the record, with position and reason."""
        report = control_with_e001.load_file(make_file("events_bad_date.csv", WRONG_DATE))
        assert report.accepted == 0
        assert len(report.rejected) == 1
        rejected = report.rejected[0]
        assert rejected.position == 1
        assert rejected.event_id == "E-003"
        assert "YYYY-MM-DD" in rejected.reason
        assert list(control_with_e001.events) == ["E-001"]

    def test_load_file_duplicate_id_is_reported_and_event_not_changed(
            self, make_file, control_with_e001):
        """Iteration 4: a duplicate ID is reported; E-001 keeps its iteration 1 values."""
        before = control_with_e001.events["E-001"]
        report = control_with_e001.load_file(
            make_file("events_duplicate_id.csv", DUPLICATE_ID))  # not confirmed
        assert report.accepted == 0
        assert len(report.rejected) == 1
        rejected = report.rejected[0]
        assert rejected.position == 1
        assert rejected.event_id == "E-001"
        assert "duplicate" in rejected.reason
        assert report.replaced == []
        assert control_with_e001.events["E-001"] == before
        assert before.description == "Two cars collided at an intersection"

    # ---- more cases from the Coding Convention (Table 8.1) ----

    def test_load_file_invalid_record_is_reported_and_others_load(self, make_file):
        """A rejected record does not stop the other records of the file."""
        control = LoadEventsControl()
        report = control.load_file(make_file(
            "events_mixed.csv", VALID, MISSING_DESCRIPTION, OTHER_VALID, WRONG_DATE))
        assert report.accepted == 2
        assert [r.position for r in report.rejected] == [2, 4]
        assert list(control.events) == ["E-001", "E-006"]

    def test_load_file_duplicate_id_is_replaced_after_confirmation(
            self, make_file, control_with_e001):
        """A duplicate ID replaces the loaded event only if the researcher confirms."""
        asked = []

        def confirm(event_id):
            asked.append(event_id)
            return True

        report = control_with_e001.load_file(
            make_file("events_duplicate_id.csv", DUPLICATE_ID), confirm)
        assert asked == ["E-001"]
        assert report.accepted == 1
        assert report.replaced == ["E-001"]
        assert report.rejected == []
        assert control_with_e001.events["E-001"].category == "rail derailment"
        assert control_with_e001.events["E-001"].date == "2026-06-20"

    def test_load_file_wrong_time_form_is_rejected(self, make_file):
        """A time that is not a real HH:MM is rejected."""
        control = LoadEventsControl()
        report = control.load_file(make_file("events_bad_time.csv", WRONG_TIME))
        assert report.accepted == 0
        assert "HH:MM" in report.rejected[0].reason
        assert control.events == {}

    def test_load_file_impossible_date_is_rejected(self, make_file):
        """A date with the right form but no real day (2026-13-40) is rejected."""
        control = LoadEventsControl()
        report = control.load_file(make_file("events_impossible_date.csv", IMPOSSIBLE_DATE))
        assert report.accepted == 0
        assert "YYYY-MM-DD" in report.rejected[0].reason

    def test_load_file_date_and_time_without_leading_zeros_are_rejected(self, make_file):
        """The form must be exactly YYYY-MM-DD and HH:MM, so 2026-4-5 is rejected."""
        control = LoadEventsControl()
        report = control.load_file(make_file("events_not_padded.csv", NOT_PADDED))
        assert report.accepted == 0
        assert "YYYY-MM-DD" in report.rejected[0].reason

    def test_load_file_same_id_twice_in_file_rejects_the_second(self, make_file):
        """The ID must be unique within the file."""
        control = LoadEventsControl()
        report = control.load_file(make_file("events_twice.csv", VALID, DUPLICATE_ID))
        assert report.accepted == 1
        assert report.rejected[0].position == 2
        assert "duplicate" in report.rejected[0].reason
        assert control.events["E-001"].category == "vehicle collision"

    def test_get_report_returns_the_latest_report(self, make_file):
        """get_report() gives the report of the latest load."""
        control = LoadEventsControl()
        report = control.load_file(make_file("events_valid.csv", VALID))
        assert control.get_report() is report

    def test_load_file_missing_file_raises_not_found(self, tmp_path):
        """A file that does not exist raises NotFoundError."""
        with pytest.raises(NotFoundError):
            LoadEventsControl().load_file(tmp_path / "no_such_file.csv")

    def test_load_file_missing_column_raises_format_error(self, make_file):
        """A file without a required column cannot be read as events."""
        path = make_file("events_no_time.csv", "E-001,vehicle collision,A,B,2026-04-12",
                         header="eventId,category,description,location,date")
        with pytest.raises(EventFormatError):
            LoadEventsControl().load_file(path)
