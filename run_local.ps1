# run_local.ps1
$env:DATABASE_URL = "sqlite:///./dev.db"
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
