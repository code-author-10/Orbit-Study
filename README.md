# Orbit Study

A tracker for time spent studying. Sessions are grouped by subject and date, and weekly targets use a rolling seven-day window.

![Orbit Study interface](docs/preview.png)

## How it works

Create a subject under Study goals and enter a weekly target in minutes. Log sessions against that subject from the dashboard. The bar chart includes days with no activity, and the streak counts consecutive days with at least one recorded session.

Records live in the `goals` and `sessions` tables. Deleting a session also updates the dashboard totals.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /api/dashboard | Goals, summaries, activity and session history |
| POST | /api/goals | Add a subject with a weekly minute target |
| POST | /api/sessions | Record a session |
| DELETE | /api/sessions/{id} | Remove a session |

## Local development

Python 3.11+ and Node.js 20+ are required. Run the following commands from the project directory.

Start the API:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

Start Vite in a second terminal:

```sh
cd frontend
npm ci
npm run dev
```

- Web interface: http://localhost:5173
- API documentation: http://localhost:8000/docs

To run both on port 8000, stop the Vite server, run `npm run build` inside `frontend/` and restart Uvicorn.

The default database is `backend/app.sqlite3`. It is created on first startup with sample records. Set the `APP_DB_PATH` environment variable to change the database location. To reset, stop the API and remove the database file.

## Tests

```sh
python -m unittest discover -s tests -v
```

## Scope

React, Vite, FastAPI and SQLite. The app is intended for local, single-user use. There is no login or user isolation; add appropriate access controls before deploying to a public server.
