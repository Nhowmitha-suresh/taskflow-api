# Task Manager API (FastAPI)

A small Task Manager REST API built with FastAPI, SQLAlchemy and PostgreSQL (SQLite fallback for local development). The project demonstrates data modeling, validation, CRUD endpoints, automatic OpenAPI docs, and container/deploy support.

Base URL (local): http://127.0.0.1:8000/api/v1

## Quick start (local)

1. Create and activate a virtual environment:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the app:

```powershell
uvicorn app.main:app --reload
```

Swagger UI: http://127.0.0.1:8000/docs

## Examples (cURL)

Create a Task (POST):

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/tasks" -H "Content-Type: application/json" \
  -d '{"title":"Write API docs","description":"Add README","status":"pending","priority":2}'
```

List Tasks (GET):

```bash
curl "http://127.0.0.1:8000/api/v1/tasks"
```

Authentication: None by default. This project includes a placeholder section in the README. For production, implement OAuth2/JWT or API key flow as required.

## Deployment

You can deploy this app to Render, Heroku or other platforms. The `Procfile` is included for Heroku/Render and a `Dockerfile` is provided for container deployment.

Set `DATABASE_URL` in the environment to point to your PostgreSQL instance before starting in production.
