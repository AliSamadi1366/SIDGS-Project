# SIDGS – Synthetic Image Dataset Generation System (Group 7)

Web application: **FastAPI (Python)** + simple **HTML/JavaScript** pages + **SQLite** + **OpenAI** models.
The design follows our SDS v1.6 (subsystems, classes and screens have the same names).

## 1. Run it (Windows)

You need **Python 3.10 or newer** (`python --version`).

```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 and load `backend/sample_data/events_sample.csv` on the Events screen.
Run the tests from the `backend` folder: `pytest`
(macOS/Linux: `source .venv/bin/activate` and `cp .env.example .env`.)

## 2. Placeholder images first, real AI last

- `.env` starts with `USE_REAL_AI=false`: the system draws **placeholder images** and calls no AI model.
  Build and test everything this way (Dr. Li: "use a placeholder image to test").
- Only when your part works, set `USE_REAL_AI=true` and paste the key in **your own `.env`**.
- Each computer may create at most `IMAGE_LIMIT` real images (default 5). The top bar shows the count.

### Image budget (200 for the whole team)

| Use                                                                                  | Images |
| ------------------------------------------------------------------------------------ | ------ |
| Each member tests real AI (4 × 5)                                                    | 20     |
| Final dataset on Seher's computer: 30 events × 4 images (A, B, C first + C improved) | 120    |
| Spare (failed tries, Video 1 demo)                                                   | 60     |

### Key safety

- **Never** put the key in code, in GitHub, in a message, on a slide or in a video. It lives only in `.env`
  (`.gitignore` already excludes it). Keep the GitHub repository **private**.

## 3. Team tasks (due Dec 10, 11:59 PM)

Search for `TODO (your name)` – every unfinished part says who owns it. An unfinished part shows
"... is not written yet (name)" on the screen, so the app always runs.

| Member                                                    | Code (files)                                                    | Screen                                                 | Tests to add                                                           |
| --------------------------------------------------------- | --------------------------------------------------------------- | ------------------------------------------------------ | ---------------------------------------------------------------------- |
| **Ali Samadi** – Event Management                         | `event_management/generate_context_control.py`                  | `events.html`: filter + search, duplicate confirmation | `test_generate_context_control.py`                                     |
| **Seher Gurel Mousselli** – Image Generation, integration | `image_generation/group_b_generator.py`, `group_c_generator.py` | `generate.html`                                        | `test_group_b_generator.py`, `test_group_c_generator.py`               |
| **Md Mahim** – Dataset (browse)                           | `dataset_management/browse_dataset_control.py`                  | `dataset.html`: details, compare A/B/C                 | `test_browse_dataset_control.py`                                       |
| **Ripudaman Singh** – Dataset (quality), AI service       | `dataset_management/quality_check_control.py`                   | `quality.html`: report table                           | `test_quality_check_control.py`, retry tests for the new AI operations |

Already done and shared (do not change without telling the team): `main.py` (routes), `database.py`,
`settings.py`, `ai_service_access/` (placeholder + OpenAI models, retry, image limit),
`LoadEventsControl` (TC1), `GroupAGenerator` (TC2), `AIServiceInterface` retry (TC4).

### Priorities (do them in this order)

1. **Everyone, Mon Dec 7:** run the template with placeholder images and tell Seher it works.
2. **Seher, Mon Dec 7:** test the key once: `USE_REAL_AI=true`, create **one** Group A image.
   If the model name gives an error, fix `IMAGE_MODEL` / `TEXT_MODEL` in `.env` and tell the team.
3. **Everyone, by Tue Dec 8 at noon:** your **control class + its test** (the core of your part).
   Groups B and C do not wait for Ali: type a context on the Generate screen and press Save.
4. **Everyone, by Tue Dec 8 night:** your **screen** TODOs; push to GitHub (no `.env`).
5. **Wed Dec 9:** Seher merges; each member tests their part with real AI (max 5 images);
   Seher creates the final dataset; everyone records Video 2.
6. **Thu Dec 10:** Seher records Video 1 and submits the source code and all videos by 11:59 PM.

If a part is not working by Tue Dec 8 night, Seher (or a volunteer) finishes it so the demo works.

### Videos (720p or better)

- **Video 1 – Project overview (5–8 min, Seher):** names and roles at the start, what SIDGS is,
  live demo with the running program: load events → context → Group A, B, C → dataset → quality check.
- **Video 2 – Individual (≤ 3 min, each member):** a short PowerPoint of your major contributions
  (your classes, screen and tests) + a demo of your part of the program.
