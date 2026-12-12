"""SIDGS web application: the API and the four screens (SDS 6).

Run:  uvicorn app.main:app --reload     then open http://127.0.0.1:8000
"""
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Query, Request, UploadFile
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import database
from app.ai_service_access import get_ai_service
from app.dataset_management.browse_dataset_control import BrowseDatasetControl
from app.dataset_management.quality_check_control import QualityCheckControl
from app.errors import NotFoundError, SidgsError
from app.event_management.context import Context
from app.event_management.event_filter import filter_events
from app.event_management.generate_context_control import GenerateContextControl, missing_fields
from app.event_management.load_events_control import LoadEventsControl
from app.image_generation.generate_image_control import GenerateImageControl
from app.settings import get_settings

settings = get_settings()
database.init_db()

app = FastAPI(title="SIDGS")
app.mount("/images", StaticFiles(directory=settings.images_dir), name="images")
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")


# ---------------- errors: every error is a short, clear message (SDS 6.1) ----------------

@app.exception_handler(NotFoundError)
def not_found(request: Request, error: NotFoundError) -> JSONResponse:
    return JSONResponse({"error": str(error)}, status_code=404)


@app.exception_handler(SidgsError)
def sidgs_error(request: Request, error: SidgsError) -> JSONResponse:
    return JSONResponse({"error": str(error)}, status_code=400)


@app.exception_handler(NotImplementedError)
def not_written_yet(request: Request, error: NotImplementedError) -> JSONResponse:
    return JSONResponse({"error": str(error)}, status_code=501)


# ---------------- main menu and status ----------------

@app.get("/")
def main_menu() -> RedirectResponse:
    return RedirectResponse("/static/index.html")


@app.get("/api/status")
def status() -> dict:
    """Shows on every screen whether real AI is used and how many images were made."""
    return {"use_real_ai": settings.use_real_ai, "images_used": database.images_used(),
            "image_limit": settings.image_limit}


# ---------------- Event Management (Ali) ----------------

@app.post("/api/events/upload")
async def upload_events(
    file: UploadFile = File(...),
    replace: bool = False,
    replace_ids: list[str] = Query(default=[]),
    preview: bool = False,
) -> dict:
    """Load an event file.

    A duplicate ID replaces the loaded event only if the researcher confirmed it:
    replace=true confirms every duplicate, replace_ids confirms the listed IDs.
    With preview=true nothing is saved: the report shows what a load would do, and
    "duplicates" lists the IDs that are already loaded (for the confirmation question).
    """
    stored = {e.event_id: e for e in database.list_events()}
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / (file.filename or "events.csv")
        path.write_bytes(await file.read())
        control = LoadEventsControl(dict(stored))
        report = control.load_file(path, lambda event_id: replace or event_id in replace_ids)
    if not preview:
        for event_id in report.replaced:
            database.save_event(control.events[event_id])
        for event in control.events.values():
            if event.event_id not in stored:
                database.save_event(event)
    return {"accepted": report.accepted, "replaced": report.replaced,
            "rejected": [vars(r) for r in report.rejected],
            "duplicates": [{"event_id": r.event_id, "description": stored[r.event_id].description}
                           for r in report.rejected if r.duplicate]}


@app.get("/api/events")
def list_events(category: str = "", search: str = "") -> list[dict]:
    """The loaded events, ordered by ID. category and search narrow the list (FR-2)."""
    return [_event_dict(e) for e in filter_events(database.list_events(), category, search)]


@app.get("/api/events/{event_id}")
def get_event(event_id: str) -> dict:
    event = database.get_event(event_id)
    if event is None:
        raise NotFoundError(f"Event {event_id} is not loaded.")
    return _event_dict(event)


@app.post("/api/events/{event_id}/context/generate")
def generate_context(event_id: str) -> dict:
    context = GenerateContextControl(get_ai_service()).generate(event_id)
    return {**vars(context), "missing": missing_fields(context)}


class ContextIn(BaseModel):
    weather: str = ""
    season: str = ""
    landmarks: str = ""
    environment: str = ""
    lighting: str = ""


@app.put("/api/events/{event_id}/context")
def save_context(event_id: str, context: ContextIn) -> dict:
    """The researcher may edit any context field before it is used (SDS 4)."""
    get_event(event_id)
    database.save_context(event_id, Context(**context.model_dump()))
    return context.model_dump()


def _event_dict(event) -> dict:
    data = {k: v for k, v in vars(event).items() if k != "context"}
    data["context"] = vars(event.context) if event.context else None
    return data


# ---------------- Image Generation (Seher) ----------------

class GenerateIn(BaseModel):
    event_id: str
    group: str


@app.post("/api/generate")
def generate(body: GenerateIn) -> dict:
    request_id = GenerateImageControl(get_ai_service()).start(body.event_id, body.group.upper())
    return {"request_id": request_id}


@app.get("/api/requests")
def requests(event_id: str | None = None) -> list[dict]:
    return GenerateImageControl(get_ai_service()).get_status(event_id)


# ---------------- Dataset Management (Mahim: browse, Ripudaman: quality) ----------------

@app.get("/api/records")
def search_records(event_id: str = "", category: str = "", group: str = "") -> list[dict]:
    return BrowseDatasetControl().search(event_id, category, group.upper())


@app.get("/api/records/{record_id}")
def record_details(record_id: int) -> dict:
    return BrowseDatasetControl().get_details(record_id)


@app.post("/api/quality/check")
def quality_check() -> dict:
    return vars(QualityCheckControl().check_dataset())


@app.post("/api/quality/normalize")
def normalize() -> dict:
    return {"converted": QualityCheckControl().normalize_images()}
