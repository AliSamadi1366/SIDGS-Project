"""BrowseDatasetControl of Dataset Management. See SDS 5.3.5.

OWNER: Md Mahim
"""
from app import database
from app.errors import NotFoundError


class BrowseDatasetControl:
    """Finds the image records that match the filters. Nothing is changed."""

    def search(self, event_id: str = "", category: str = "", group: str = "") -> list[dict]:
        """Return the records that match every filter that is not empty.

        Each record is a dict with: record_id, event_id, category, grp, prompt,
        image_file, context_used, feedback, source_record, revision_number, created_at.
        """
        records = database.all_records()
        # TODO (Mahim):
        #   Keep only the records whose event_id, category and grp match the filters
        #   (an empty filter matches everything), and return them.
        #   Then write tests/dataset_management/test_browse_dataset_control.py.
        raise NotImplementedError("Browse Dataset is not written yet (Mahim).")

    def get_details(self, record_id: int) -> dict:
        """Return the full record of one image.

        Raises:
            NotFoundError: No record has this ID.
        """
        # TODO (Mahim): use database.get_record(record_id); raise NotFoundError if it is None.
        raise NotImplementedError("Image details are not written yet (Mahim).")
