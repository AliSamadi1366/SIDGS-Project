"""QualityCheckControl of Dataset Management. See SDS 5.3.6.

OWNER: Ripudaman Singh
"""
from app import database
from app.dataset_management.quality_report import QualityReport
from app.settings import get_settings

REQUIRED_FIELDS = ("event_id", "grp", "prompt", "image_file")


class QualityCheckControl:
    """Checks the dataset and converts all images to one common format."""

    def check_dataset(self) -> QualityReport:
        """Check every record and the image folder; return a QualityReport.

        A record passes if its image file exists, its event is loaded and the
        required fields are filled. Image files that no record refers to are
        also reported. The check does not change the dataset.
        """
        report = QualityReport()
        records = database.all_records()
        images_dir = get_settings().images_dir
        # TODO (Ripudaman):
        #   For each record: check (images_dir / record["image_file"]).is_file(),
        #   database.get_event(record["event_id"]) is not None, and REQUIRED_FIELDS not empty.
        #   report.add_problem(f"Record {id}: <reason>") for each problem.
        #   Also report files in images_dir that no record refers to.
        #   report.set_counts(checked, passed); return report
        raise NotImplementedError("Run Quality Check is not written yet (Ripudaman).")

    def normalize_images(self, size: int = 1024) -> int:
        """Convert all images to PNG, size x size (FR-9); return how many were converted.

        If the file extension changes, update the record with database.update_image_file().
        The original is replaced only after the new file is saved.
        """
        # TODO (Ripudaman): use Pillow:
        #   from PIL import Image
        #   with Image.open(path) as image: image.convert("RGB").resize((size, size)).save(new_path, "PNG")
        raise NotImplementedError("Normalize Images is not written yet (Ripudaman).")
