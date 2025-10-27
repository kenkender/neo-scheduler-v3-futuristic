# Neo Scheduler (v3) — Conference Room Support Assignment

What's new:
- Futuristic dark/neon UI theme
- 24-hour time selectors (HH:MM) with validation
- Staff: edit & delete
- Rooms: edit (name/floor/section)
- Meetings & Assignments show room floor

Run locally:
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/ (UI), http://127.0.0.1:8000/docs (API).
